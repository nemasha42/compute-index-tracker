from __future__ import annotations

import json
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import numpy as np
import pytest
from test_store import IV, NOW, price

from cit.registry import Index, load_registry
from cit.regression import _sentence, fit, regress, update_report
from cit.store import Ledger, RunBundle


def simulate(
    n: int, noise: float = 0, k: int = 3, static: int = 0, sparse: bool = False, walk: bool = False
) -> dict[str, object]:
    rng = np.random.default_rng(42)
    x = rng.uniform(2, 4, k) * np.exp(
        np.cumsum((rng.random((n, k)) < 0.3) * rng.normal(0, 0.05, (n, k)), axis=0)
    )
    if static:
        x[:, :static] = x[0, :static]
    weights = np.array([0.5, 0.3, 0.2]) if k == 3 else np.full(k, 1 / k)
    y = x @ weights + rng.normal(0, noise, n)
    if walk:
        y = 3 + rng.normal(0, 0.03, n).cumsum()
    if sparse:
        x[: 3 * n // 10, 0] = np.nan
    return fit(
        x,
        y,
        [str(i) for i in range(k)],
        ["neocloud", "hyperscaler"] * (k // 2) + ["other"] * (k % 2),
        [NOW.date() + timedelta(days=i) for i in range(n)],
    )


@pytest.mark.parametrize("n,noise,tol", [(60, 0, 0.0001), (104, 0.01, 0.03)])
def test_recovery(n: int, noise: float, tol: float) -> None:
    result = simulate(n, noise)
    assert result["status"] == "usable"
    for model in result["models"]:
        weights = [w["weight"] for w in model["weights"]]
        assert min(weights) >= 0 and abs(sum(weights) - 1) < 1e-9
        assert weights == pytest.approx([0.5, 0.3, 0.2], abs=tol)
        if noise:
            assert 0.007 < model["rmse_out"] < 0.015


def test_screening() -> None:
    assert simulate(60, static=3)["status"] == "insufficient_movement"
    assert simulate(60, walk=True)["status"] != "usable"
    for static, sparse, expected in [(2, False, ["2", "static"]), (0, True, ["1", "2"])]:
        result = simulate(60, static=static, sparse=sparse)
        assert [w["name"] for w in result["models"][1]["weights"]] == expected
    assert [m["kind"] for m in simulate(25, k=6)["models"]] == ["by_type"]


@pytest.mark.parametrize("n", [0, 1, 19])
def test_ledger(tmp_path: Path, n: int) -> None:
    registry = load_registry(Path("config"))
    registry.indices.clear()
    registry.indices["i"] = Index(
        id="i",
        name="GPU",
        publisher="A",
        gpu_family="h100",
        unit="usd_per_gpu_hour",
        frequency="daily",
        max_age_days=1,
        input_type="list_prices",
        region="any",
        homepage_url="https://gpu.test/",
        source_id="a",
        summary="Daily GPU prices",
    )
    ledger = Ledger(tmp_path / "ledger")
    for i in range(n + 2 if n else 0):
        day = NOW + timedelta(days=i)
        rows = (
            [replace(IV, unit="usd_per_gpu_hour", observed_at=day, as_of=day.date())]
            if i < n
            else []
        )
        ledger.write_run(
            RunBundle(
                day.strftime("%Y%m%dT%H%M%SZ"),
                "scheduled",
                day,
                day,
                index_values=rows,
                prices=[price("a", "2", 4 + i)],
            )
        )
    report = tmp_path / "report.md"
    output = tmp_path / "data.json"
    regress(ledger, registry, report, output)
    row = json.loads(output.read_bytes())["indices"][0]
    assert row["status"] == "insufficient_data" and row["n"] == n
    assert str(n) in row["sentence"] and "20" in row["sentence"]
    assert "weights" not in output.read_text() and "weights" not in report.read_text()


def test_markers(tmp_path: Path) -> None:
    path = tmp_path / "report.md"
    prefix = b"before\r\n<!-- regression:start -->"
    suffix = b"<!-- regression:end -->\r\nafter"
    path.write_bytes(prefix + suffix)
    update_report(path, "new")
    assert path.read_bytes() == prefix + b"\nnew\n" + suffix
    stamp = path.stat().st_mtime_ns
    update_report(path, "new")
    assert path.stat().st_mtime_ns == stamp
    path.write_bytes(prefix)
    with pytest.raises(ValueError):
        update_report(path, "new")


@pytest.mark.parametrize(
    ("input_type", "words"),
    [
        ("undisclosed", "The publisher does not say what data this index is built from, so"),
        ("mixed", "This index is built from a mix of data types, so"),
        ("transactions", "This index is built from actual transactions, so"),
    ],
)
def test_input_type_wording(input_type: str, words: str) -> None:
    index = replace(load_registry(Path("config")).indices["babbage"], input_type=input_type)
    empty = {"status": "not_applicable", "n": 0, "n_needed": 20, "models": []}
    assert words not in _sentence(index, empty, 0.0)
    model = {
        "kind": "by_type",
        "status": "weak",
        "reasons": ["there are too few changes"],
        "unidentified": ["other"],
        "retrospective": {"rmse_out": None},
    }
    fitted = {"status": "weak", "n": 30, "n_needed": 20, "models": [model]}
    assert words in _sentence(index, fitted, 1.0)
