from __future__ import annotations

import shutil
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal as D
from pathlib import Path
from typing import Any

import pytest

from cit.models import (
    Correction,
    Document,
    DocumentChange,
    IndexValue,
    Price,
    SchemaError,
    Section,
    SourceStatus,
    usd_per_gpu_hour,
)
from cit.registry import ConfigError, load_registry
from cit.series import cell_series, index_series
from cit.store import AppendOnlyError, Ledger, RunBundle

NOW = datetime(2027, 1, 4, tzinfo=UTC)
RID = "20270104T000000Z"
HASH = "a" * 64
OBS = {
    "source_id": "a",
    "point_kind": "latest",
    "observed_at": NOW,
    "source_url": "https://gpu.test/",
    "response_sha256": HASH,
    "parser_version": "1",
}
IV = IndexValue(
    **OBS,
    index_id="i",
    value_text=" $ 2.00 ★",
    value=D(2),
    unit="index_points",
    unit_text=None,
    as_of=NOW.date(),
    as_of_text=None,
    as_of_basis="shown",
)
DOC = Document(
    doc_id="d",
    doc_kind="terms",
    url="https://gpu.test/",
    retrieved_at=NOW,
    http_status=200,
    content_type="text/plain",
    byte_length=4,
    raw_sha256=HASH,
    text_sha256=HASH,
    extractor_version="1",
    same_as=None,
    sections=[Section(heading="Cost", text_sha256=HASH, char_count=4, numbers=[], terms={})],
)
CHANGE = DocumentChange(
    doc_id="d",
    change_type="first_seen",
    previous_record_id=None,
    new_record_id=f"do-{RID}-00001",
    sections=[],
    summary="First observation.",
)
STATUS = SourceStatus(
    source_id="a",
    status="ok",
    error_class=None,
    message=None,
    http_status=200,
    rows=1,
    notes=[],
    started_at=NOW,
    finished_at=NOW,
)
TARGET = f"iv-{RID}-00001"
VOID = Correction(
    target_record_id=TARGET, action="void", replacement=None, reason="incorrect", created_at=NOW
)


def price(provider: str, value: str, day: int = 4) -> Price:
    return Price(
        **OBS,
        provider_id=provider,
        provider_type="neocloud",
        service_type="vm",
        gpu_model="h100-sxm",
        gpu_model_text="H100",
        gpu_count=1,
        price_date=NOW.date().replace(day=day),
        statistic="posted",
        region="us",
        region_text=None,
        commitment="on_demand",
        term_months=None,
        commitment_text=None,
        price_text=value,
        price=D(value),
        currency="USD",
        price_unit="gpu_hour",
        usd_per_gpu_hour=D(value),
        normalisation="per GPU hour",
        offer_gpus=None,
        available=True,
    )


def bundle(day: int, **kwargs: Any) -> RunBundle:
    time = NOW.replace(day=day)
    return RunBundle(time.strftime("%Y%m%dT%H%M%SZ"), "manual", time, time, **kwargs)


@pytest.mark.parametrize(
    "row,prefix,key",
    [
        (IV, "iv", "unit"),
        (price("a", "2"), "pr", "region"),
        (DOC, "do", "doc_kind"),
        (CHANGE, "dc", "change_type"),
        (STATUS, "ss", "status"),
        (VOID, "co", "action"),
    ],
)
def test_records(row: Any, prefix: str, key: str) -> None:
    obj = replace(row, record_id=f"{prefix}-{RID}-00001", run_id=RID)
    data = obj.to_json()
    assert type(obj).from_json(data) == obj
    for bad in (
        data | {key: "invalid"},
        data | {"extra": 1},
        {k: v for k, v in data.items() if k != key},
    ):
        with pytest.raises(SchemaError, match=key + "|extra"):
            type(obj).from_json(bad)


def test_heading() -> None:
    data = replace(DOC, record_id=f"do-{RID}-00001", run_id=RID).to_json()
    data["sections"][0]["heading"] = "x" * 81
    with pytest.raises(SchemaError, match="heading"):
        Document.from_json(data)


@pytest.mark.parametrize(
    "amount,unit,count,months,expected",
    [
        ("98.32", "instance_hour", 8, None, "12.290000"),
        ("1460", "gpu_month", 1, None, "2.000000"),
        ("140160", "instance_term", 8, 12, "2.000000"),
        ("0.05", "gpu_minute", 1, None, "3.000000"),
        ("1.0000005", "gpu_hour", 1, None, "1.000000"),
    ],
)
def test_normalise(amount: str, unit: str, count: int, months: int | None, expected: str) -> None:
    assert str(usd_per_gpu_hour(D(amount), "USD", unit, count, months)) == expected
    assert usd_per_gpu_hour(D(amount), "EUR", unit, count, months) is None


def test_write(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "ledger")
    path = ledger.write_run(bundle(4, index_values=[IV]))
    original = {p: p.read_bytes() for p in path.iterdir()}
    for day in [4, 3]:
        with pytest.raises(AppendOnlyError):
            ledger.write_run(bundle(day))
    assert original == {p: p.read_bytes() for p in path.iterdir()}
    assert next(ledger.read(IndexValue)).value_text == IV.value_text
    with pytest.raises(SchemaError):
        ledger.write_run(bundle(5, source_status=[replace(STATUS, message="x" * 301)]))
    assert ledger.run_ids() == [RID]
    assert [p.name for p in (tmp_path / ".staging").iterdir()] == [".lock"]


def test_corrections(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "ledger")
    ledger.write_run(bundle(4, index_values=[IV]))
    ledger.write_run(bundle(5, corrections=[VOID]))
    assert not list(ledger.read(IndexValue))
    edit = replace(VOID, action="replace", replacement={"value": "3"})
    ledger.write_run(bundle(6, corrections=[edit]))
    assert next(ledger.read(IndexValue)).value == 3
    assert next(ledger.read(IndexValue, corrected=False)).value == 2
    assert ledger.verify() == []
    with pytest.raises(SchemaError, match="value_text"):
        ledger.write_run(bundle(7, corrections=[replace(edit, replacement={"value_text": "3"})]))


@pytest.mark.parametrize(
    "issue",
    [
        "missing manifest",
        "missing file",
        "hash mismatch",
        "row count",
        "unlisted",
        "broken chain",
        "schema error",
        "duplicate",
        "run_id",
        "year",
        "missing correction",
        "not correctable",
        "earlier run",
    ],
)
def test_verify(tmp_path: Path, issue: str) -> None:
    source = Ledger(tmp_path / "source")
    source.write_run(bundle(4, index_values=[IV]))
    end = source.write_run(bundle(5, index_values=[IV], corrections=[VOID]))
    ledger = Ledger(tmp_path / "ledger")
    shutil.copytree(source.root, ledger.root)
    folder = ledger.root / "2027" / end.name
    path = folder / "index_values.jsonl"
    manifest = folder / "manifest.json"
    if issue == "missing manifest":
        manifest.unlink()
    elif issue == "missing file":
        path.unlink()
    elif issue == "hash mismatch":
        path.write_bytes(path.read_bytes() + b" ")
    elif issue == "row count":
        path.write_bytes(b"")
    elif issue == "unlisted":
        (folder / "other").touch()
    elif issue == "broken chain":
        manifest.write_text(manifest.read_text().replace(RID, end.name))
    elif issue == "schema error":
        path.write_text("{}")
    elif issue == "duplicate":
        path.write_bytes(path.read_bytes() * 2)
    elif issue == "run_id":
        path.write_text(path.read_text().replace(end.name, RID))
    elif issue == "year":
        folder.parent.rename(ledger.root / "2028")
    else:
        path = folder / "corrections.jsonl"
        target = {
            "missing correction": TARGET[:-1] + "9",
            "not correctable": TARGET.replace("iv", "ss"),
            "earlier run": TARGET.replace(RID, end.name),
        }[issue]
        path.write_text(path.read_text().replace(TARGET, target))
    assert any(issue in str(error) for error in ledger.verify())


def test_series() -> None:
    registry = load_registry(Path("config"))
    rows = [
        price("A", "2"),
        price("A", "2.20"),
        price("B", "3"),
        price("C", "4"),
        price("A", "2.20", 7),
        price("B", "3", 7),
        price("A", "3", 14),
    ]
    key = ("h100", "neocloud", "us", "on_demand")
    first, second, last = cell_series(rows, registry)[key]
    assert (first.level, second.level, second.chg, last.chg) == (D(3), D("2.60"), D(".05"), None)
    cells = cell_series(
        [
            replace(rows[0], region="global"),
            replace(rows[2], region="unknown"),
            replace(rows[1], statistic="mean"),
        ],
        registry,
    )
    assert cells[key][0].providers == 1
    assert cells["h100", "any", "any", "on_demand"][0].providers == 2
    assert cells.excluded_rows == 1
    assert index_series([IV, replace(IV, value=D(3))])["i"][0].restated


def test_registry(tmp_path: Path) -> None:
    shutil.copytree("config", tmp_path, dirs_exist_ok=True)
    (tmp_path / "sources.toml").write_text('[[source]]\nkind="invalid"')
    with pytest.raises(ConfigError) as exc:
        load_registry(tmp_path)
    assert all(key in str(exc.value) for key in ("kind", "urls", "min_rows"))


def test_configured_ledger(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "ledger", registry=load_registry(Path("config")))
    with pytest.raises(SchemaError, match="source_id"):
        ledger.write_run(bundle(4, index_values=[IV]))


def test_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from cit.__main__ import main

    shutil.copytree("config", tmp_path / "config")
    monkeypatch.chdir(tmp_path)
    ledger = Ledger(Path("data/ledger"))
    ledger.write_run(
        RunBundle(
            "20200101T000000Z",
            "manual",
            NOW.replace(year=2020, day=1),
            NOW.replace(year=2020, day=1),
            index_values=[replace(IV, source_id="babbage", index_id="babbage")],
        )
    )
    monkeypatch.setattr(
        "sys.argv",
        [
            "cit",
            "correct",
            "--target",
            TARGET.replace(RID, "20200101T000000Z"),
            "--action",
            "replace",
            "--set",
            "value=4",
            "--reason",
            "revision",
        ],
    )
    assert main() == 0
    assert next(ledger.read(IndexValue)).value == 4
    monkeypatch.setattr("sys.argv", ["cit", "verify"])
    assert main() == 0
