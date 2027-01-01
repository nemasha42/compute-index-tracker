"""Public Hugging Face datasets of GPU prices (all downloaded without an account)."""

from __future__ import annotations

import json
from typing import Any

import pyarrow.parquet as pq  # type: ignore[import-untyped]

from ..context import Context
from ..model import (
    Row,
    aggregate,
    count_text,
    gpu_model,
    number,
    provider_name,
    term_name,
)
from .util import csv_records, day_of, hf_files, hf_url, snapshot_stamp

AFH = "afhubbard/gpu-prices"
UNITED = "united-compute/gpu-prices"
KINGY = "kingy-ai/kingy-gpu-rental-prices"
CMP = "computemarketprice/gpu-rental-prices"
GRP = "gpurentalprices/gpu-rental-prices"
TANOD = "tanod/cloud-gpu-list-prices"
LANTERN = "lantern-works/gpu-cloud-prices"


def _flag(value: object) -> str:
    return "" if value is None else str(bool(value)).lower()


def parse_afhubbard(records: list[dict[str, Any]], retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in records:
        model = gpu_model(str(rec.get("gpu_type") or ""), number(rec.get("gpu_memory_gb")))
        count, total = number(rec.get("gpu_count")), number(rec.get("price_per_hour"))
        if model is None or count is None or total is None or rec.get("quality") not in ("ok", None):
            continue
        rows.append(Row(day_of(rec["timestamp"]), provider_name(str(rec["provider"])), model,
                        count_text(count), str(rec.get("region") or ""),
                        "spot" if rec.get("is_spot") else "on_demand", total / count,
                        _flag(rec.get("available")), "hf_afhubbard", retrieved))
    return rows


def collect_afhubbard(ctx: Context) -> list[Row]:
    rows: list[Row] = []
    for path in hf_files(ctx, AFH):
        if not path.endswith(".parquet"):
            continue
        local, retrieved = ctx.fetch.save(hf_url(AFH, path),
                                          ctx.dir("hf_afhubbard") / path.rsplit("/", 1)[1])
        rows += aggregate(parse_afhubbard(pq.read_table(local).to_pylist(), retrieved), "min")
    return aggregate(rows, "min")


def parse_united(daily: list[dict[str, Any]], retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in daily:
        model, count = gpu_model(str(rec.get("gpu_id") or "")), number(rec.get("gpu_count"))
        price = number(rec.get("price_avg"))
        share = rec.get("in_stock_share")
        if price is None:  # sold out all day: only the list price is known
            price = number(rec.get("list_price_per_hour"))
        if model is None or count is None or price is None:
            continue
        rows.append(Row(day_of(rec["date"]), provider_name(str(rec["provider_id"])), model,
                        count_text(count), "", term_name(str(rec["pricing"])), price,
                        "" if share is None else _flag(share > 0), "hf_united_compute",
                        retrieved))
    return rows


def parse_united_offers(offers: list[dict[str, Any]], retrieved: str) -> list[Row]:
    """Current offers, one row per listed region. Prices are already per GPU-hour."""
    rows: list[Row] = []
    for rec in offers:
        model, count = gpu_model(str(rec.get("gpu_id") or "")), number(rec.get("gpu_count"))
        price = number(rec.get("price_per_hour")) or number(rec.get("list_price_per_hour"))
        if model is None or count is None or price is None or rec.get("currency") != "USD":
            continue
        regions = json.loads(rec.get("regions") or "[]")
        for region in regions or [""]:
            if isinstance(region, dict):
                region = region.get("id") or region.get("location") or ""
            rows.append(Row(day_of(rec["checked_at"]), provider_name(str(rec["provider_id"])),
                            model, count_text(count), str(region),
                            term_name(str(rec["pricing"])), price,
                            _flag(rec.get("in_stock")), "hf_united_compute_offers", retrieved))
    return rows


def collect_united(ctx: Context) -> list[Row]:
    folder = ctx.dir("hf_united_compute")
    stamp = snapshot_stamp()
    daily, when_daily = ctx.fetch.save(hf_url(UNITED, "data/daily_prices.parquet"),
                                       folder / f"daily_prices_{stamp}.parquet")
    offers, when_offers = ctx.fetch.save(hf_url(UNITED, "data/offers.parquet"),
                                         folder / f"offers_{stamp}.parquet")
    return (aggregate(parse_united(pq.read_table(daily).to_pylist(), when_daily), "min")
            + aggregate(parse_united_offers(pq.read_table(offers).to_pylist(), when_offers),
                        "min"))


def parse_kingy(text: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        variant = rec.get("variant") or ""
        model = gpu_model(f"{rec.get('gpu', '')} {variant if variant != 'HGX' else 'SXM'}")
        price = number(rec.get("usd_per_gpu_hour"))
        if model is None or price is None or rec.get("status") != "current":
            continue
        region = rec.get("region") or ""
        if region in ("not region-specific", "global marketplace"):
            region = ""
        rows.append(Row(day_of(rec["snapshot_date"]), provider_name(rec["provider"]), model,
                        count_text(rec.get("gpus_per_quote")), region,
                        term_name(rec["pricing_type"]), price, "", "hf_kingy", retrieved))
    return rows


def parse_cmp(text: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        model = gpu_model(rec.get("chip") or "")
        price = number(rec.get("price_usd_per_hour"))
        if model is None or price is None:
            continue
        offers = rec.get("offer_count") or ""
        region = rec.get("region") or ""
        rows.append(Row(day_of(rec["date"]), provider_name(rec["source"]), model, "",
                        "" if region == "multi" else region, "on_demand", price,
                        offers if offers.isdigit() else "", "hf_computemarketprice", retrieved))
    return rows


def parse_grp(text: str, retrieved: str) -> list[Row]:
    data = json.loads(text)
    rows: list[Row] = []
    # A provider whose fetch failed has old prices carried forward: not an observation.
    stale = {name for name, status in (data.get("providers") or {}).items()
             if isinstance(status, dict) and status.get("stale")}
    for rec in data.get("offers", []):
        if rec.get("provider") in stale:
            continue
        model = gpu_model(str(rec.get("gpu") or ""), number(rec.get("vram_gb")))
        price = number(rec.get("usd_hr"))
        if model is None or price is None:
            continue
        stock = str(rec.get("availability") or "")
        rows.append(Row(str(data["date"]), provider_name(str(rec["provider"])), model, "",
                        str(rec.get("region") or ""), term_name(str(rec.get("kind") or "")),
                        price, "" if stock == "not-reported" else stock, "hf_gpurentalprices",
                        retrieved))
    return rows


def parse_tanod(text: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        model = gpu_model(rec.get("chip") or "", number(rec.get("gpu_mem_gb")))
        if model is None or rec.get("source_status") != "ok":
            continue
        for column, term in (("od_per_gpu_h", "on_demand"), ("spot_per_gpu_h", "spot")):
            price = number(rec.get(column))
            if price is not None:
                rows.append(Row(day_of(rec["snapshot_date"]), provider_name(rec["provider"]),
                                model, count_text(rec.get("gpus")), rec.get("region") or "",
                                term, price, "", "hf_tanod", retrieved))
    return rows


def parse_tanod_akash(text: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        model = gpu_model(rec.get("chip") or "")
        price = number(rec.get("median_usd_per_gpu_hour"))
        if model is not None and price is not None:
            rows.append(Row(day_of(rec["snapshot_date"]), "akash", model, "", "", "on_demand",
                            price, count_text(rec.get("gpus_available")) or "0",
                            "hf_tanod_akash", retrieved))
    return rows


def parse_lantern(text: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        model = gpu_model(rec.get("gpu_model") or "", number(rec.get("vram_gb")))
        price = number(rec.get("hourly_usd"))
        if model is None or price is None or rec.get("status") != "ranked":
            continue
        rows.append(Row(day_of(rec["date"]), provider_name(rec["vendor"]), model,
                        count_text(rec.get("gpu_count")), "", term_name(rec["pricing_type"]),
                        price, "", "hf_lantern", retrieved))
    return rows


def _fetch_text(ctx: Context, dataset: str, path: str, folder: str) -> tuple[str, str]:
    name = path.rsplit("/", 1)[-1]
    local, retrieved = ctx.fetch.save(hf_url(dataset, path),
                                      ctx.dir(folder) / f"{snapshot_stamp()}_{name}")
    return local.read_text(), retrieved


def collect_kingy(ctx: Context) -> list[Row]:
    return aggregate(parse_kingy(*_fetch_text(ctx, KINGY, "observations.csv", "hf_kingy")), "min")


def collect_cmp(ctx: Context) -> list[Row]:
    text = _fetch_text(ctx, CMP, "gpu_prices_by_source.csv", "hf_computemarketprice")
    return aggregate(parse_cmp(*text), "median")


def collect_grp(ctx: Context) -> list[Row]:
    rows: list[Row] = []
    for path in hf_files(ctx, GRP):
        if path.startswith("data/snapshots/") and path.endswith(".json"):
            local, retrieved = ctx.fetch.save(
                hf_url(GRP, path), ctx.dir("hf_gpurentalprices") / path.rsplit("/", 1)[1])
            rows += aggregate(parse_grp(local.read_text(), retrieved), "min")
    return rows


def collect_tanod(ctx: Context) -> list[Row]:
    rows = parse_tanod(*_fetch_text(ctx, TANOD, "gpu-prices-history.csv", "hf_tanod"))
    rows += parse_tanod_akash(
        *_fetch_text(ctx, TANOD, "akash-gpu-prices-history.csv", "hf_tanod"))
    return aggregate(rows, "min")


def collect_lantern(ctx: Context) -> list[Row]:
    return aggregate(parse_lantern(*_fetch_text(ctx, LANTERN, "gpu_daily.csv", "hf_lantern")),
                     "min")
