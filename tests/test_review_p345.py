"""Regression tests for the findings in reviews/phases-3-5.md (browser ones are in tests/js)."""

from __future__ import annotations

import csv
import json
import shutil
import time
import tomllib
from collections.abc import Iterator
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path
from typing import Any

import httpx
import pytest
from test_collection import REG, ROOT, START, URL, Clock, page
from test_store import CHANGE, DOC, IV, NOW, RID, STATUS, bundle, price

from cit.collect import Collector
from cit.documents import compare, extract, load_documents
from cit.http import PoliteClient, RobotsDisallowed, SourceDeadlineExceeded
from cit.models import Document, DocumentChange, IndexValue, Price, SourceStatus
from cit.replay import main as replay_main
from cit.series import cell_series, index_series
from cit.sitebuild import build_site, documents, downloads
from cit.sources.gcp import parse as parse_gcp
from cit.sources.jarvis import parse as parse_jarvis
from cit.sources.spheron_sgpi import parse as parse_spheron
from cit.store import Ledger

DOCS = load_documents(Path("config/documents.toml"), REG)
BANNER = b"<main><h1>Terms</h1>Rent B200 GPUs today from $2.99 per hour.</main>"
SPHERON_HEAD = "date,index_code,gpu,sku,tier,status,median_usd_per_gpu_hour,providers"


def stored(row: Any, prefix: str, run: str = RID) -> Any:
    return replace(row, record_id=f"{prefix}-{run}-00001", run_id=run)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def test_01_disappearing_configuration_is_not_a_price_change() -> None:
    def listing(value: str, day: int, shape: str) -> Price:
        return replace(price("a", value, day), machine_shape=shape, run_id=RID)

    rows = [
        listing("1.49", 4, "80GB"),
        listing("0.89", 4, "40GB"),
        listing("1.49", 7, "80GB"),
    ]
    _, last = cell_series(rows, REG)["h100", "neocloud", "us", "on_demand"]
    assert (last.matched_offers, last.chg) == (1, D(0))
    for name, parser in (("gcp", parse_gcp), ("jarvis", parse_jarvis)):
        body = (ROOT / name / "page.html").read_bytes()
        found = parser([page(body)], REG.sources[name], REG).rows
        assert found and all(isinstance(r, Price) and r.machine_shape for r in found)


def test_04_slow_stream_stops_at_the_source_deadline() -> None:
    clock = Clock()
    sent = []

    def drip() -> Iterator[bytes]:
        for _ in range(100):
            clock.t += 20
            sent.append(clock.t)
            yield b"x"

    def handle(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(200, content=drip())

    client = PoliteClient(httpx.MockTransport(handle), clock=clock.time, sleep=clock.sleep)
    with pytest.raises(SourceDeadlineExceeded):
        client.get(URL)
    assert len(sent) <= 10
    assert not issubclass(SourceDeadlineExceeded, OSError)


def test_04_hard_deadline_and_job_budget(tmp_path: Path) -> None:
    registry = replace(REG, sources=dict(REG.sources))
    registry.sources["modal"] = replace(REG.sources["modal"], budget_seconds=1)
    requests = []

    def handle(req: httpx.Request) -> httpx.Response:
        requests.append(req.url.path)
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        time.sleep(6)  # a read that never yields, so only the alarm can stop it
        return httpx.Response(200)

    client = PoliteClient(httpx.MockTransport(handle), sleep=lambda seconds: None)
    collector = Collector(registry, Ledger(tmp_path / "a"), client, started_at=START)
    began = time.monotonic()
    (status,) = collector.run({}, {"modal"}).source_status
    assert time.monotonic() - began < 4
    assert (status.status, status.error_class) == ("failed", "SourceDeadlineExceeded")

    requests.clear()
    late = Collector(registry, Ledger(tmp_path / "b"), client, started_at=START)
    late.stop_at = time.monotonic()
    (status,) = late.run({}, {"modal"}).source_status
    assert status.error_class == "SourceDeadlineExceeded" and not requests


def test_05_unpublished_run_is_replayed_on_the_new_tip(tmp_path: Path) -> None:
    value = replace(IV, source_id="babbage", index_id="babbage")
    ours = bundle(5, index_values=[replace(value, value=D(3), value_text="3")])
    base = Ledger(tmp_path / "base")
    base.write_run(bundle(4, index_values=[value]))
    shutil.copytree(base.root, tmp_path / "local")
    folder = Ledger(tmp_path / "local").write_run(ours)
    shutil.copytree(base.root, tmp_path / "remote")
    remote = Ledger(tmp_path / "remote")
    remote.write_run(bundle(6, index_values=[value]))
    only = tmp_path / "unpublished" / "2027" / folder.name
    shutil.copytree(folder, only)

    assert replay_main([str(tmp_path / "unpublished"), "--ledger", str(remote.root)]) == 0
    assert remote.verify() == []
    assert [r.value for r in remote.read(IndexValue)] == [D(2), D(2), D(3)]
    assert len(remote.run_ids()) == 3
    workflow = Path(".github/workflows/collect.yml").read_text()
    assert "python -m cit.replay" in workflow and "git rebase" not in workflow


def test_06_unrepresentable_fixings_are_quarantined() -> None:
    rows = [
        f"2027-01-0{n},X,B200,B200_SXM6,spot,full,{value},3"
        for n, value in enumerate(["300", "1e22", "7.5"], 1)
    ]
    body = "\n".join([SPHERON_HEAD, *rows]).encode()
    parsed = parse_spheron([page(body)], REG.sources["spheron-sgpi"], REG)
    assert [r.value for r in parsed.rows if isinstance(r, IndexValue)] == [D("7.5")]
    assert len(parsed.skipped) == 2


def test_07_banner_is_not_the_terms() -> None:
    cfg = DOCS["jarvis-terms"]
    assert cfg.url == "https://jarvislabs.ai/termsandservice/page.md"
    assert cfg.format == "markdown"
    with pytest.raises(ValueError, match="substantive"):
        extract(page(b"# Terms of Services\n\nRent B200 GPUs today."), cfg)

    real = extract(page(b"# Terms of Services\n\n" + b"You agree to these clauses. " * 80), cfg)
    assert DOC.sections
    section = DOC.sections[0]
    banner = replace(
        DOC,
        doc_id="jarvis-terms",
        record_id=f"do-{RID}-00001",
        sections=[replace(section, heading="(start)", char_count=81)],
    )
    repeat = replace(banner, record_id=f"do-{RID}-00002", same_as=banner.record_id, sections=None)
    current = replace(real, record_id=f"do-{RID}-00003")
    saved, events = compare(current, [banner, repeat])
    assert saved.sections and [e.change_type for e in events] == ["first_seen"]


def test_07_banner_page_fails_monitoring(tmp_path: Path) -> None:
    def handle(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(200, content=BANNER)

    clock = Clock()
    client = PoliteClient(httpx.MockTransport(handle), clock=clock.time, sleep=clock.sleep)
    collector = Collector(REG, Ledger(tmp_path / "ledger"), client, started_at=START)
    run = collector.run(DOCS, {"doc:jarvis-terms"})
    assert [s.status for s in run.source_status] == ["failed"] and not run.documents


def test_12_provisional_grpi_readings_are_not_monthly_values() -> None:
    def fixing(day: date, value: int, seen: int) -> IndexValue:
        return replace(
            IV,
            index_id="gpurentalprices-grpi",
            as_of=day,
            value=D(value),
            observed_at=NOW + timedelta(days=seen),
        )

    rows = [
        fixing(date(2026, 12, 28), 110, 0),
        fixing(date(2026, 12, 31), 111, 0),
        fixing(date(2027, 1, 15), 112, 15),
        fixing(date(2027, 1, 31), 113, 27),  # seen on the last day itself: still moving
        fixing(date(2027, 1, 31), 114, 28),
    ]
    points = index_series(rows)["gpurentalprices-grpi"]
    assert [(p.as_of, p.value) for p in points] == [
        (date(2026, 12, 31), D(111)),
        (date(2027, 1, 31), D(114)),
    ]


def test_13_regression_failure_still_deploys(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(*args: Any, **kwargs: Any) -> None:
        raise ValueError("singular matrix")

    monkeypatch.setattr("cit.regression.regress", broken)
    ledger = Ledger(tmp_path / "ledger")
    ledger.write_run(bundle(4, index_values=[replace(IV, index_id="mpw-llm")]))
    out = tmp_path / "_site"
    build_site(ledger, out)
    assert read_json(out / "data/regression.json")["status"] == "unavailable"
    # Finding 9: the site is told which basket each ModelPriceWatch level belongs to.
    (point,) = read_json(out / "data/index_series.json")["series"]["mpw-llm"]
    assert point["basket"] == "expanded"
    collect = Path(".github/workflows/collect.yml").read_text()
    assert "continue-on-error: true" in collect and "always() && !cancelled()" in collect
    assert "cit regress" not in Path(".github/workflows/site.yml").read_text()


def test_14_robots_rate_limit_is_a_temporary_refusal() -> None:
    clock = Clock()
    limited = True
    calls = []

    def handle(req: httpx.Request) -> httpx.Response:
        calls.append(req.url.path)
        if req.url.path == "/robots.txt" and limited:
            return httpx.Response(429, headers={"Retry-After": "90"})
        return httpx.Response(200, content=b"")

    client = PoliteClient(httpx.MockTransport(handle), clock=clock.time, sleep=clock.sleep)
    with pytest.raises(RobotsDisallowed):
        client.get(URL)
    client.start_source()
    with pytest.raises(RobotsDisallowed):
        client.get(URL)
    assert calls == ["/robots.txt"]
    limited = False
    clock.t += 91
    client.start_source()
    assert client.get(URL).status == 200


def test_15_16_downloads_guard_formulas_and_carry_credits(tmp_path: Path) -> None:
    values = [
        replace(IV, source_id="babbage", index_id="babbage", value_text="\uff1d2"),
        replace(IV, source_id="benchlm-token", index_id="benchlm-token-mid", value_text="\n+2"),
    ]
    ledger = Ledger(tmp_path / "ledger")
    ledger.write_run(bundle(4, index_values=values))
    data = tmp_path / "data"
    data.mkdir()
    downloads(ledger, data)
    with (data / "downloads/index_values.csv").open(newline="", encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    assert [r["value_text"] for r in rows] == ["'\uff1d2", "'\n+2"]
    assert [r.value_text for r in ledger.read(IndexValue)] == ["\uff1d2", "\n+2"]
    assert "Babbage Index | https://www.babbageindex.com/methodology | CC BY 4.0" in rows[0]["credit"]
    assert "BenchLM Token Price Index" in rows[1]["credit"]
    assert "by-nc/4.0" in rows[1]["credit"] and "derived" in rows[1]["modifications"]
    index = read_json(data / "downloads/index.json")
    assert {c[0] for c in index["credits"]} >= {"Babbage Index", "BenchLM Token Price Index"}
    assert "derived" in index["notice"]


def test_17_every_excluded_row_is_counted(tmp_path: Path) -> None:
    unknown = replace(price("b", "3"), price_unit="instance_unknown", usd_per_gpu_hour=None)
    rows = [price("a", "2"), unknown]
    ledger = Ledger(tmp_path / "ledger")
    ledger.write_run(bundle(4, prices=rows))
    documents(ledger, REG, tmp_path)
    excluded = read_json(tmp_path / "health.json")["excluded_rows"]
    assert excluded["unknown_rate"] == 1
    assert sum(excluded.values()) + 1 == len(rows)


def test_18_indicative_status_is_kept() -> None:
    body = Path("tests/fixtures/index-spheron-sgpi.csv").read_bytes()
    parsed = parse_spheron([page(body)], REG.sources["spheron-sgpi"], REG)
    row = next(
        r
        for r in parsed.rows
        if isinstance(r, IndexValue)
        and r.index_id == "spheron-sgpi-b200-spot"
        and r.as_of == date(2026, 12, 11)
    )
    assert (row.quality, row.provider_count) == ("indicative", 2)
    point = index_series([row])["spheron-sgpi-b200-spot"][0]
    assert (point.quality, point.provider_count) == ("indicative", 2)


def test_20_first_observation_is_not_a_change(tmp_path: Path) -> None:
    ident = "spheron-sgpi-methodology"
    seen: Document = replace(DOC, doc_id=ident, doc_kind="methodology")
    first: DocumentChange = replace(CHANGE, doc_id=ident)
    status: SourceStatus = replace(STATUS, source_id="doc:" + ident)
    ledger = Ledger(tmp_path / "ledger")
    ledger.write_run(
        bundle(4, documents=[seen], document_changes=[first], source_status=[status])
    )
    documents(ledger, REG, tmp_path)
    content = read_json(tmp_path / "methodology.json")
    entry = next(d for d in content["documents"] if d["doc_id"] == ident)
    assert (entry["first_seen"], entry["last_changed"]) == ("2027-01-04", None)
    assert entry["status"] != "changed" and entry["needs_capture"]


def test_20_benchlm_base_months_match_the_series() -> None:
    series = json.loads(Path("tests/fixtures/index-benchlm-token.json").read_text())["series"]
    indices = tomllib.loads(Path("config/indices.toml").read_text())["index"]
    for tier in ("frontier", "mid", "budget"):
        rows = [r for r in series if r.get(tier) is not None]
        base = min(rows, key=lambda r: datetime.strptime(r["month"], "%Y-%m"))
        summary = next(i["summary"] for i in indices if i["id"] == "benchlm-token-" + tier)
        assert float(base[tier]) == 100 and f"100 = {base['month']}" in summary
