"""One regression test for each review finding in tasks/06-review-fixes.md."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray
from test_store import CHANGE, DOC, IV, NOW, RID, VOID, bundle, price

from cit.models import IndexValue, Price, Record, RunKind, SchemaError
from cit.registry import Index, load_registry
from cit.regression import Panel, _replay, _walk, analyse, fit, price_views, regress
from cit.series import cell_series, provider_series
from cit.sources import ParseResult
from cit.sources.jarvis import parse as parse_jarvis
from cit.store import AppendOnlyError, Ledger, RunBundle, Version

REG = load_registry(Path("config"))
GPU = Index(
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
TYPES = ["neocloud", "hyperscaler", "other"]
type Matrix = NDArray[np.float64]


def dates(n: int) -> list[date]:
    return [NOW.date() + timedelta(days=i) for i in range(n)]


def stamp(day: int) -> datetime:
    return NOW + timedelta(days=day)


def offer_row(provider: str, value: str, day: int, run: int | None = None, **kw: Any) -> Price:
    """A stored price for the date `day`, observed in the run of date `run`."""
    seen = stamp(day if run is None else run)
    fields: dict[str, Any] = {
        "price_date": stamp(day).date(),
        "observed_at": seen,
        "record_id": f"pr-{seen:%Y%m%dT%H%M%SZ}-00001",
    }
    return replace(price(provider, value), **(fields | kw))


def walks(n: int, k: int, seed: int = 7) -> Matrix:
    rng = np.random.default_rng(seed)
    jumps = (rng.random((n, k)) < 0.3) * rng.normal(0, 0.05, (n, k))
    level: Matrix = rng.uniform(2, 4, k) * np.exp(np.cumsum(jumps, axis=0))
    return level


def run_fit(x: Matrix, y: Matrix, types: list[str] | None = None) -> dict[str, Any]:
    k = x.shape[1]
    return fit(x, y, [str(i) for i in range(k)], types or TYPES[:k], dates(len(y)))


def test_01_constant_basket_is_not_usable() -> None:
    step = walks(60, 1)[:, 0] - 3
    x = np.column_stack((3 + step, 3 - step))
    y = 3 + np.random.default_rng(1).normal(0, 0.05, 60)
    result = run_fit(x, y, ["neocloud", "neocloud"])
    head = result["models"][0]
    assert result["status"] == "weak"
    assert head["rmse_out"] < head["rmse_last"], "beating the previous value is not enough"
    assert all(model["status"] == "weak" for model in result["models"])


def test_02_identical_and_collinear_weights_are_withheld() -> None:
    x = walks(60, 3)
    x[:, 1] = x[:, 0]
    result = run_fit(x, x @ [0.5, 0.3, 0.2])
    model = result["models"][1]
    assert model["combined"] == ["0+1"]
    assert [w["name"] for w in model["weights"]] == ["0+1", "2"]
    x = walks(60, 3)
    x[:, 2] = (x[:, 0] + x[:, 1]) / 2
    model = run_fit(x, x @ [0.5, 0.3, 0.2])["models"][1]
    assert model["weights_reliability"] == "not_identified"
    assert model["weights"] == [] and model["unidentified"] == ["0", "1", "2"]


def versions(rows: Sequence[Record]) -> list[Version[Any]]:
    return [Version(r, r.observed_at, None) for r in rows]  # type: ignore[attr-defined]


def index_row(day: int, value: float, seen: int) -> IndexValue:
    text = f"{value:.6f}"
    return replace(
        IV,
        unit="usd_per_gpu_hour",
        value=D(text),
        value_text=text,
        as_of=stamp(day).date(),
        observed_at=stamp(seen),
    )


@pytest.mark.parametrize("published_late", [False, True])
def test_03_index_history_learned_later_is_not_used(published_late: bool) -> None:
    n = 40
    x = walks(n, 2)
    prices = [offer_row(p, f"{x[d, i]:.6f}", d) for d in range(n) for i, p in enumerate("ab")]
    values = [
        index_row(d, x[d] @ [0.6, 0.4], n if published_late else d) for d in range(n)
    ]
    result = analyse(GPU, dates(n), versions(values), price_views(versions(prices), REG))
    model = result["models"][0]
    if published_late:
        assert model["n_predictions"] == 0 and model["status"] == "weak"
        assert model["retrospective"]["n_predictions"] > 0
    else:
        assert model["n_predictions"] > 0 and model["status"] == "usable"


def test_05_selection_uses_only_the_training_window() -> None:
    n = 40
    x = walks(n, 2)
    x[:, 1] = 3.0
    later = x.copy()
    later[-3:, 1] = [3.2, 3.4, 3.6]
    errors = []
    for panel_x in (x, later):
        panel = Panel(panel_x, panel_x[:, 0], ["a", "b"], ["neocloud"] * 2, dates(n))
        errors.append(_walk(_replay(panel)[: n - 4], "by_provider"))
    assert errors[0] == errors[1]
    assert errors[0]["n_predictions"] > 0


def test_05_coverage_screen_uses_only_the_training_window() -> None:
    n = 60
    x = walks(n, 2)
    y = x[:, 0].copy()
    x[:12, 1] = np.nan  # covers 80% of the whole sample, but of no earlier window
    model = run_fit(x, y, ["neocloud"] * 2)["models"][0]
    # Every date from the sixteenth on is predicted, without the provider that was not yet
    # covered; choosing providers on the whole sample would start twelve dates later.
    assert model["n_predictions"] == n - 15


def test_06_backfill_does_not_override_observed_price() -> None:
    rows = [
        offer_row("a", "2", 0),
        offer_row("a", "9", 0, run=1, point_kind="history"),
        offer_row("a", "5", 0, gpu_count=2),
    ]
    series = provider_series(rows, REG)
    (point,) = series["a", "h100", "any", "on_demand"]
    assert point.value == D("3.5")
    assert [(r.kept, r.conflicting) for r in series.revisions] == [(D(2), D(9))]


def test_07_index_unit_is_enforced(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "ledger", registry=REG)
    wrong = replace(IV, source_id="babbage", index_id="babbage", unit="usd_per_gpu_hour")
    with pytest.raises(SchemaError, match="unit"):
        ledger.write_run(bundle(4, index_values=[wrong]))
    result = analyse(GPU, dates(1), versions([IV]), price_views([], REG))
    assert result["status"] == "invalid_units"


def test_08_change_uses_matched_offers() -> None:
    rows = [
        offer_row("a", "2", 0, region="us"),
        offer_row("a", "4", 0, region="eu"),
        offer_row("a", "2", 1, region="us"),
    ]
    point = cell_series(rows, REG)["h100", "any", "any", "on_demand"][-1]
    assert point.chg == 0 and point.matched_offers == 1
    assert point.level == 2


def test_09_serverless_stays_out_of_vm_series() -> None:
    rows = [offer_row("a", "2", 0), offer_row("modal", "9", 0, service_type="serverless_gpu")]
    series = provider_series(rows, REG)
    assert {key[0] for key in series} == {"a"}
    assert series.excluded_rows == 1


@pytest.mark.parametrize("alias", ["direct", "symlink", "hardlink", "staging", "same"])
def test_10_outputs_cannot_touch_the_ledger(tmp_path: Path, alias: str) -> None:
    ledger = Ledger(tmp_path / "ledger")
    target = ledger.write_run(bundle(4, index_values=[IV])) / "manifest.json"
    before = target.read_bytes()
    output, report = tmp_path / "data.json", tmp_path / "report.md"
    if alias == "direct":
        output = target
    elif alias == "symlink":
        output.symlink_to(target)
    elif alias == "hardlink":
        os.link(target, output)
    elif alias == "staging":
        output = tmp_path / ".staging" / "data.json"
    else:
        report = output
    with pytest.raises(ValueError):
        regress(ledger, load_registry(Path("config")), report, output)
    assert target.read_bytes() == before
    assert ledger.verify() == []


def test_11_concurrent_writers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    barrier = threading.Barrier(2)
    original = Ledger.run_ids

    def meet(self: Ledger) -> list[str]:
        found = original(self)
        try:
            barrier.wait(timeout=0.5)
        except threading.BrokenBarrierError:
            # Expected with the lock: the other writer cannot get here at the same time.
            barrier.reset()
        return found

    failures: list[Exception] = []

    def write(day: int) -> None:
        try:
            Ledger(tmp_path / "ledger").write_run(bundle(day, index_values=[IV]))
        except (AppendOnlyError, SchemaError, OSError) as exc:
            failures.append(exc)

    with monkeypatch.context() as patch:
        patch.setattr(Ledger, "run_ids", meet)
        threads = [threading.Thread(target=write, args=(day,)) for day in (4, 5)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    assert Ledger(tmp_path / "ledger").verify() == []
    assert all(isinstance(exc, AppendOnlyError) for exc in failures)


def test_12_corrections_are_checked_against_the_registry(tmp_path: Path) -> None:
    loose = Ledger(tmp_path / "ledger")
    loose.write_run(bundle(4, prices=[price("a", "2")]))
    edit = replace(
        VOID,
        target_record_id=f"pr-{RID}-00001",
        action="replace",
        replacement={"gpu_model": "h100-sxmm"},
    )
    strict = Ledger(tmp_path / "ledger", registry=REG)
    with pytest.raises(SchemaError, match="gpu_model"):
        strict.write_run(bundle(5, corrections=[edit]))
    loose.write_run(bundle(5, corrections=[edit]))
    assert any("gpu_model" in v.message for v in strict.verify())


def test_15_correction_runs_add_no_observations(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "ledger")

    def write(d: int, kind: RunKind, **rows: Any) -> None:
        ledger.write_run(
            RunBundle(f"{stamp(d):%Y%m%dT%H%M%SZ}", kind, stamp(d), stamp(d), **rows)
        )

    def price_of(d: int) -> list[Price]:
        return [offer_row("a", "2", d, record_id="")]

    write(0, "scheduled", index_values=[index_row(0, 2, 0)], prices=price_of(0))
    target = f"iv-{stamp(0):%Y%m%dT%H%M%SZ}-00001"
    edit = replace(VOID, target_record_id=target, action="replace", replacement={"value": "3"})
    write(1, "correction", corrections=[edit])
    # The fixing for day 1 is only learned on day 2: day 1 was not an observation date.
    late = [index_row(1, 2, 2), index_row(2, 2, 2)]
    write(2, "scheduled", index_values=late, prices=price_of(2))
    registry = load_registry(Path("config"))
    registry.indices.clear()
    registry.indices["i"] = replace(GPU, max_age_days=5)
    regress(ledger, registry, None, tmp_path / "data.json")
    assert json.loads((tmp_path / "data.json").read_bytes())["indices"][0]["n"] == 2


def test_16_no_retained_provider_means_no_observations() -> None:
    values = [index_row(d, 2 + d / 100, d) for d in range(30)]
    prices = [offer_row("a", "2", d) for d in range(5)]
    result = analyse(GPU, dates(30), versions(values), price_views(versions(prices), REG))
    assert result["n"] == 0 and result["status"] == "insufficient_coverage"
    assert result["providers_excluded"] == 1 and "coverage" in result["sentence"]


def test_17_each_model_has_its_own_status() -> None:
    x = walks(60, 3)
    x[:, 1] = 6 - x[:, 0]  # the two neoclouds cancel out in their type average
    result = run_fit(x, x @ [0.6, 0.1, 0.3], ["neocloud", "neocloud", "other"])
    by_type, by_provider = result["models"]
    assert result["headline"] == "by_type" and result["status"] == by_type["status"]
    assert by_provider["status"] == "usable" and not by_provider["reasons"]
    assert by_type["status"] == "weak" and by_type["reasons"]


def test_18_simulation_is_reproducible() -> None:
    command = [sys.executable, "scripts/simulate_regression.py", "--trials", "1"]
    first, second = (
        subprocess.run(command, check=True, capture_output=True, text=True).stdout
        for _ in range(2)
    )
    assert first == second and "two identical providers" in first


@pytest.mark.parametrize(
    "case", ["missing", "other_doc", "later", "content", "chain", "new_record", "previous"]
)
def test_21_document_references(tmp_path: Path, case: str) -> None:
    ledger = Ledger(tmp_path / "ledger")
    ledger.write_run(bundle(4, documents=[DOC], document_changes=[CHANGE]))
    first = f"do-{RID}-00001"
    repeat = replace(DOC, retrieved_at=NOW.replace(day=5), same_as=first, sections=None)
    documents, changes = [repeat], []
    if case == "missing":
        documents = [replace(repeat, same_as=f"do-{RID}-00009")]
    elif case == "other_doc":
        documents = [replace(repeat, doc_id="other")]
    elif case == "later":
        documents = [replace(repeat, retrieved_at=NOW.replace(day=3))]
    elif case == "content":
        documents = [replace(repeat, text_sha256="b" * 64)]
    elif case == "chain":
        ledger.write_run(bundle(5, documents=[repeat]))
        documents = [replace(repeat, same_as="do-20270105T000000Z-00001")]
    elif case == "new_record":
        changes = [replace(CHANGE, new_record_id=first)]
    else:
        # The "previous" snapshot is from the same run, so it is not an earlier state.
        documents = [repeat, repeat]
        changes = [
            replace(
                CHANGE,
                change_type="changed",
                previous_record_id="do-20270106T000000Z-00002",
                new_record_id="do-20270106T000000Z-00001",
            )
        ]
    with pytest.raises(SchemaError):
        ledger.write_run(bundle(6, documents=documents, document_changes=changes))
    assert ledger.verify() == []


def test_jarvis_unpriced_cell_is_skipped_with_reason() -> None:
    from cit.http import Page

    body = Path("tests/fixtures/synthetic/jarvis/page.html").read_bytes()
    body = body.replace(b"<span>$3.11</span>", b"<span>Sold out</span>")
    page = Page("https://prices.test/", "https://prices.test/", 200, "", body, "a" * 64, NOW)
    result: ParseResult = parse_jarvis([page], REG.sources["jarvis"], REG)
    assert len(result.rows) == 5
    assert result.skipped == ["no on_demand price shown: 'NVIDIA H100' shows 'Sold out'"]

