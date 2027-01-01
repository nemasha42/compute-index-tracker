"""Medienor/gpu-price-tracker: hourly live prices and a Wayback-based list-price backfill.

https://github.com/Medienor/gpu-price-tracker . Backfill rows cite the archived page.
"""

from __future__ import annotations

from ..context import Context
from ..model import Row, aggregate, gpu_model, number, split_tier, term_name
from ..net import GitRepo
from .util import csv_records, day_of

NAME = "medienor"
WAYBACK = "medienor_wayback"
REPO = "https://github.com/Medienor/gpu-price-tracker.git"


def parse_backfill(text: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        model, price = gpu_model(rec.get("gpu") or ""), number(rec.get("price"))
        if model is not None and price is not None:
            provider, term = split_tier(rec["source"], term_name(rec["market"]))
            rows.append(Row(day_of(rec["date"]), provider, model, "", "", term, price, "",
                            WAYBACK, retrieved))
    return rows


def parse_live(text: str, retrieved: str) -> list[Row]:
    """Keep the last reading of each UTC day per provider, GPU and market."""
    last: dict[tuple[str, str, str, str], tuple[str, float, str]] = {}
    for rec in csv_records(text):
        model, price = gpu_model(rec.get("gpu") or ""), number(rec.get("median"))
        if model is None or price is None:
            continue
        provider, term = split_tier(rec["source"], term_name(rec["market"]))
        key = (day_of(rec["ts"]), provider, model, term)
        if key not in last or rec["ts"] >= last[key][0]:
            last[key] = (rec["ts"], price, "")
    return [Row(day, provider, model, "", "", term, price, available, NAME, retrieved)
            for (day, provider, model, term), (_, price, available) in last.items()]


def collect(ctx: Context) -> list[Row]:
    repo = GitRepo(REPO, ctx.dir(NAME) / "repo")
    repo.sync()
    retrieved = repo.fetched_at()
    rows: list[Row] = []
    for path in repo.files("origin/HEAD", "data"):
        if path.startswith("data/backfill/") and path.endswith(".csv"):
            rows += parse_backfill(repo.show(f"origin/HEAD:{path}"), retrieved)
        elif path.startswith("data/prices/") and path.endswith(".csv"):
            rows += parse_live(repo.show(f"origin/HEAD:{path}"), retrieved)
    return aggregate(rows, "min")
