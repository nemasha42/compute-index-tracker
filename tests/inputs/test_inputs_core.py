"""Schema, naming, aggregation, the append-only table, HTTP retries and run isolation."""

from __future__ import annotations

import csv
from pathlib import Path

import httpx
import pytest

from cit_inputs.collect import run
from cit_inputs.context import Context
from cit_inputs.model import HEADER, Row, aggregate, append_rows, gpu_model, number
from cit_inputs.net import Fetcher, FetchError, RobotsDisallowed


def row(price: float = 2.0, available: str = "", day: str = "2025-01-01") -> Row:
    return Row(day, "p", "H100", "1", "r", "on_demand", price, available, "s",
               "2025-01-02T00:00:00Z")


@pytest.mark.parametrize(("name", "memory", "expected"), [
    ("H100", None, "H100"), ("NVIDIA H100SXM", None, "H100-SXM"),
    ("A100SXM440GB", None, "A100-40GB-SXM"), ("A100", 80.0, "A100-80GB"),
    ("h200-nvl", None, "H200-NVL"), ("GB200", None, None), ("A10G", None, None),
    ("H100 MIG 1g.10gb", None, None), ("RTX 4090", None, None),
])
def test_gpu_model(name: str, memory: float | None, expected: str | None) -> None:
    assert gpu_model(name, memory) == expected


def test_number() -> None:
    assert number("$1,234.50") == 1234.5
    for bad in (None, "", "n/a", "0", "-1", True, "nan"):
        assert number(bad) is None


def test_aggregate_prefers_offers_in_stock_and_counts_them() -> None:
    result = aggregate([row(1.0, "0"), row(3.0, "1"), row(5.0, "1")], "median")
    assert [(r.usd_per_gpu_hour, r.available) for r in result] == [(4.0, "2")]
    with pytest.raises(ValueError):
        aggregate([], "mean")


def test_table_is_append_only(tmp_path: Path) -> None:
    table = tmp_path / "prices.csv"
    assert append_rows(table, [row()]) == 1
    first = table.read_text()
    assert append_rows(table, [row(9.0), row(day="2025-01-02")]) == 1
    assert table.read_text().startswith(first)
    with table.open() as handle:
        assert next(csv.reader(handle)) == HEADER


def fetcher(handler: httpx.MockTransport) -> Fetcher:
    return Fetcher(httpx.Client(transport=handler), pace=0.0, backoff=0.0)


@pytest.mark.parametrize(("status", "calls"), [(429, 3), (503, 3), (403, 1), (404, 1)])
def test_retry_only_transient_errors(status: int, calls: int) -> None:
    seen: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(status)

    with pytest.raises(FetchError):
        fetcher(httpx.MockTransport(handle)).get("https://host.test/x", check_robots=False)
    assert len(seen) == calls


def test_robots_is_respected() -> None:
    def handle(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="User-agent: *\nDisallow: /private\n")

    client = fetcher(httpx.MockTransport(handle))
    with pytest.raises(RobotsDisallowed):
        client.get("https://host.test/private/x")


def test_a_failed_source_never_fails_the_run(tmp_path: Path) -> None:
    def broken(ctx: Context) -> list[Row]:
        raise KeyError("changed schema")

    context = Context(raw=tmp_path, fetch=Fetcher(pace=0.0))
    results = run(context, tmp_path / "prices.csv",
                  {"broken": broken, "good": lambda ctx: [row()]})
    assert results["broken"].startswith("failed: KeyError")
    assert results["good"] == "1 rows read, 1 appended"
