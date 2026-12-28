from __future__ import annotations

import csv
import json
import re
from dataclasses import replace
from pathlib import Path
from typing import Any

import httpx
import pytest
from bs4 import BeautifulSoup
from test_store import IV, NOW, STATUS, VOID, bundle, price

from cit.registry import load_registry
from cit.sitebuild import build_site, check_site, gpu_label
from cit.store import Ledger


def read(data: Path, name: str) -> dict[str, Any]:
    obj: dict[str, Any] = json.loads((data / f"{name}.json").read_text())
    assert obj["schema"] == 1
    return obj


def test_build(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "ledger")
    out = tmp_path / "public"
    data = out / "data"
    build_site(ledger, out)
    assert read(data, "meta")["run_count"] == 0
    assert read(data, "prices/index")["files"] == []
    assert read(data, "index_series")["series"] == {}
    first = replace(IV, index_id="babbage", source_id="babbage", value_text="=2")
    rows = [price("aws", "2"), price("aws", "2.20"), price("azure", "3"), price("oracle", "4")]
    ledger.write_run(
        bundle(
            4,
            index_values=[first],
            prices=rows,
            source_status=[replace(STATUS, source_id="babbage")],
        )
    )
    build_site(ledger, out)
    assert read(data, "meta")["run_count"] == 1
    revised = replace(first, value_text="3", value=IV.value + 1, observed_at=NOW.replace(day=7))
    failed = replace(
        STATUS,
        status="failed",
        source_id="babbage",
        message="@failure",
        started_at=NOW.replace(day=7),
        finished_at=NOW.replace(day=7),
    )
    ledger.write_run(
        bundle(
            7,
            index_values=[revised],
            prices=[price("aws", "2.20", 7), price("azure", "3", 7)],
            source_status=[failed],
            corrections=[replace(VOID, action="replace", replacement={"value": "2.1"})],
        )
    )
    build_site(ledger, out)
    assert read(data, "meta")["run_count"] == 2
    assert read(data, "index_series")["series"] == {
        "babbage": [{"d": "2027-01-04", "v": 3, "first": 2.1, "restated": True}]
    }
    indices = {i["id"]: i for i in read(data, "indices")["indices"]}
    assert indices["babbage"]["latest"]["value"] == 3
    assert not indices["silicondata-gpu"]["collected"]
    methods = read(data, "methodology")
    assert methods["changes"] == []
    assert any(
        doc["source_id"] == "babbage" and doc["kind"] == "methodology"
        for doc in methods["documents"]
    )
    assert read(data, "regression")["indices"][0]["status"] == "not_collected"
    assert read(data, "futures")["contracts"][0]["code"] == "GPU1"
    assert (
        next(s for s in read(data, "health")["sources"] if s["id"] == "babbage")["status"]
        == "failed"
    )
    assert read(data, "downloads/index")["counts"]["corrections"] == 1
    assert {f["gpu"] for f in read(data, "prices/index")["files"]} == {"h100", "h100-sxm"}
    for key in ("h100", "h100-sxm"):
        cell = next(
            c
            for c in read(data, "prices/" + key)["cells"]
            if c["type"] == "neocloud" and c["region"] == "us"
        )
        assert cell["points"] == [
            {"d": "2027-01-04", "v": 3, "n": 3, "chg": None},
            {"d": "2027-01-07", "v": 2.6, "n": 2, "chg": 0.05},
        ]
    with (data / "downloads/index_values.csv").open() as stream:
        row = next(csv.DictReader(stream))
        assert row["value_text"] == "'=2" and row["corrected"] == "True"
    assert "'@failure" in (data / "downloads/source_status.csv").read_text()

    def snapshot() -> dict[Path, bytes]:
        return {
            f: re.sub(rb'"generated_at": "[^"]+"', b"", f.read_bytes())
            for f in out.rglob("*")
            if f.is_file()
        }

    before = snapshot()
    build_site(ledger, out)
    assert snapshot() == before


def test_paths() -> None:
    for page in Path("site/static").glob("*"):
        assert "innerHTML" not in page.read_text()
        if page.suffix == ".html":
            for tag in BeautifulSoup(page.read_text(), "html.parser").select("[src],[href]"):
                url = str(tag.get("src") or tag["href"])
                assert not url.startswith("/")
                assert url.startswith(("https://", "http://")) or (page.parent / url).is_file()
                assert "silicondata.com" not in url
    for flow in Path(".github/workflows").glob("*.y*ml"):
        for path in re.findall(r"uses:\s*(\./\S+)", flow.read_text()):
            assert Path(path).is_file()


def test_check_site(monkeypatch: pytest.MonkeyPatch) -> None:
    paths: list[str] = []

    def respond(request: httpx.Request) -> httpx.Response:
        paths.append(request.url.path)
        if len(paths) == 1:
            return httpx.Response(503)
        return httpx.Response(200, json={"schema": 1, "last_run_id": "20270104T000000Z"})

    client = httpx.Client(
        base_url="https://gpu.test/tracker/", transport=httpx.MockTransport(respond)
    )

    def local_client(**kwargs: Any) -> httpx.Client:
        return client

    delays: list[float] = []
    monkeypatch.setattr(httpx, "Client", local_client)
    monkeypatch.setattr("cit.sitebuild.time.sleep", delays.append)
    check_site("https://gpu.test/tracker/", "20270104T000000Z")
    assert delays == [5]
    assert paths[1:] == [
        "/tracker/" + name + ".html"
        for name in ("index", "basis", "futures", "methodology", "data")
    ] + ["/tracker/data/" + name + ".json" for name in ("meta", "indices", "index_series")]


def test_gpu_labels_are_distinct_and_plain() -> None:
    reg = load_registry(Path("config"))
    keys = set(reg.gpu_models) | {model.family for model in reg.gpu_models.values()}
    keys -= {"basket", "token", "basket-unspecified", "token-unspecified"}
    labels = [gpu_label(key, reg) for key in keys]
    assert len(set(labels)) == len(labels)
    assert gpu_label("a100", reg) == "A100 (all versions)"
    assert gpu_label("a100-unspecified", reg) == "A100 (version not stated by seller)"
    assert gpu_label("a100-sxm", reg) == "A100 SXM"
