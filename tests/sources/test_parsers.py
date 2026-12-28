from __future__ import annotations

import re
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from importlib import import_module
from pathlib import Path

import pytest

from cit.http import Page
from cit.models import IndexValue, Price
from cit.registry import load_registry
from cit.sources import ParseResult

REG = load_registry(Path("config"))
SAMPLES = Path("tests/fixtures/synthetic")
STAMP = datetime(2026, 9, 3, 6, 7, 8, tzinfo=UTC)
URL = "https://prices.test/offers"
PRICES = {
    "clore": ("12.{n}1", "H100", "instance_unknown", 2, "on_demand_usd", "marketplace"),
    "cirrascale": ("$3.{n}1", "HGX H100", "gpu_hour", 1, "As low as $3.{n}1/GPUhr", "neocloud"),
    "modal": ("$0.0004{n}", "Nvidia H100", "gpu_second", 1, "per second", "neocloud"),
    "jarvis": ("$3.{n}1", "NVIDIA H100", "gpu_hour", 1, "On-demand / hr", "neocloud"),
    "gcp": ("$16.{n}1", "H100", "instance_hour", 4, "Price (USD)", "hyperscaler"),
    "gpuhunt": ("16.{n}1", "H100", "instance_hour", 4, None, "hyperscaler"),
}
INDEXES = {
    "benchlm-token": ("-frontier", "index_points", "index"),
    "mpw-llm": ("", "other", "USD/Mtok"),
    "spheron-sgpi": ("-h100-on-demand", "usd_per_gpu_hour", "USD/GPU-hour"),
    "gpurentalprices-grpi": ("", "index_points", "index"),
    "babbage": ("", "index_points", "index"),
}


def read(ident: str) -> bytes:
    return next((SAMPLES / ident).glob("page.*")).read_bytes()


def parse(ident: str, body: bytes) -> ParseResult:
    mod = import_module("cit.sources." + ident.replace("-", "_"))
    assert callable(mod.fetch)
    page = Page(URL, URL, 200, "", body, sha256(body).hexdigest(), STAMP)
    return mod.parse([page], REG.sources[ident], REG)


@pytest.mark.parametrize("ident", [*PRICES, *INDEXES])
def test_source(ident: str) -> None:
    body = read(ident)
    result = parse(ident, body)
    assert not result.skipped
    common = {
        "source_id": ident,
        "observed_at": STAMP,
        "source_url": URL,
        "response_sha256": sha256(body).hexdigest(),
        "parser_version": "1",
    }
    rows = result.rows[::2] if ident == "jarvis" else result.rows
    assert len(rows) == 3
    for n, row in enumerate(rows, 1):
        if ident in INDEXES:
            suffix, unit, label = INDEXES[ident]
            text = f"13.{n}1"
            month = f"2025-0{n}"
            stamp = month if ident == "benchlm-token" else month + "-18"
            assert row == IndexValue(
                **common,
                index_id=ident + suffix,
                quality="full" if ident=="spheron-sgpi" else None,
                point_kind="latest" if n == 3 else "history",
                value_text=text,
                value=Decimal(text),
                unit=unit,
                unit_text=label,
                as_of=STAMP.date().replace(year=2025, month=n, day=1 if stamp == month else 18),
                as_of_text=stamp,
                as_of_basis="shown",
            )
        else:
            pattern, model, unit, count, label, company = PRICES[ident]
            text = pattern.format(n=n)
            amount = Decimal(text.removeprefix("$"))
            hourly = (
                None if ident == "clore" else amount * (3600 if ident == "modal" else 1) / count
            )
            floor = ident == "cirrascale"
            aggregate = ident == "gpuhunt"
            assert row == Price(
                **common,
                point_kind="latest",
                provider_id="gcp" if aggregate else ident,
                provider_type=company,
                service_type={"clore": "marketplace_offer", "modal": "serverless_gpu"}.get(
                    ident, "vm"
                ),
                gpu_model="h100-unspecified",
                gpu_model_text=model,
                machine_shape={"jarvis":"80 | 6 | 90","gcp":f"fake-{n} | GPUs: 4"}.get(ident),
                gpu_count=count,
                price_date=STAMP.date(),
                statistic="min" if floor else "posted",
                region="us" if aggregate else "unknown",
                region_text="us-east1" if aggregate else None,
                commitment="unknown" if floor or ident == "modal" else "on_demand",
                term_months=None,
                commitment_text=label.format(n=n) if label else None,
                price_text=text,
                price=amount,
                currency="USD",
                price_unit=unit,
                usd_per_gpu_hour=hourly,
                normalisation=f"{unit} to USD/GPU-hour, count {count}"
                if hourly is not None
                else "period or exchange rate unavailable",
                offer_gpus=count if count > 1 else None,
                available=True if ident == "clore" else None,
            )


@pytest.mark.parametrize("ident", [*PRICES, *INDEXES])
def test_layout_drift(ident: str) -> None:
    body = read(ident)
    if ident == "modal":
        assert not parse(ident, re.sub(rb"0\.0004[123]", b"", body)).rows
        damaged = parse(ident, body.replace(b"0.00041", b"invalid"))
        assert len(damaged.skipped) == 1 and len(damaged.rows) == 2
        return
    missing = b'""' if body.startswith(b"{") else b""
    broken = b'"invalid"' if body.startswith(b"{") else b"invalid"
    assert not parse(ident, re.sub(rb"(?:0\.0004|1[236]\.|[23]\.)[123]1", missing, body)).rows
    result = parse(ident, re.sub(rb"(?:0\.0004|1[236]\.|[23]\.)11", broken, body, count=1))
    assert len(result.skipped) == 1
    assert len(result.rows) == (5 if ident == "jarvis" else 2)


def test_exclusions() -> None:
    data = read("gpuhunt")
    for provider in [*REG.sources["gpuhunt"].drop_providers, "newprovider"]:
        assert not parse("gpuhunt", data.replace(b"gcp.csv", provider.encode() + b".csv")).rows
    assert not parse("babbage", read("babbage").replace(b"2025", b"2027")).rows
