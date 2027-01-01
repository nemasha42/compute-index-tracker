"""SkyPilot catalog: one snapshot per day from the git history of its public repository.

https://github.com/skypilot-org/skypilot-catalog (provider list prices by region).
Prices in vms.csv are per instance; they are divided by the accelerator count.
"""

from __future__ import annotations

import logging
import re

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
from ..net import GitRepo
from .util import csv_records

log = logging.getLogger(__name__)

NAME = "skypilot"
REPO = "https://github.com/skypilot-org/skypilot-catalog.git"
_FILE = re.compile(r"^catalogs/v(\d+)/([a-z0-9_]+)/vms\.csv$")


def latest_files(files: dict[str, str]) -> dict[str, str]:
    """provider -> blob of its vms.csv in the highest schema version present."""
    best: dict[str, tuple[int, str]] = {}
    for path, blob in files.items():
        match = _FILE.match(path)
        if match:
            version, provider = int(match.group(1)), match.group(2)
            if provider not in best or version > best[provider][0]:
                best[provider] = (version, blob)
    return {provider: blob for provider, (_, blob) in best.items()}


Quote = tuple[str, str, str, str, float]  # model, count, region, term, usd per GPU-hour


def parse(text: str) -> list[Quote]:
    quotes: list[Quote] = []
    for rec in csv_records(text):
        count = number(rec.get("AcceleratorCount"))
        model = gpu_model(rec.get("AcceleratorName") or "")
        if model is None or count is None:
            continue
        region = (rec.get("Region") or "").strip()
        for column, term in (("Price", "on_demand"), ("SpotPrice", "spot")):
            price = number(rec.get(column))
            if price is not None:
                community = (rec.get("InstanceType") or "").endswith("_COMMUNITY")
                name = term_name(term) + ("_community" if community else "")
                quotes.append((model, count_text(count), region, name, price / count))
    return quotes


def collect(ctx: Context) -> list[Row]:
    repo = GitRepo(REPO, ctx.dir(NAME) / "repo")
    repo.sync()
    retrieved = repo.fetched_at()
    parsed: dict[str, list[Quote]] = {}
    rows: list[Row] = []
    for day, commit in repo.daily_commits(ctx.since, ("catalogs",)):
        daily: list[Row] = []
        for provider, blob in latest_files(repo.files(commit, "catalogs")).items():
            if blob not in parsed:
                parsed[blob] = parse(repo.show(blob))
            daily += [Row(day, provider_name(provider), model, count, region, term, price, "",
                          NAME, retrieved)
                      for model, count, region, term, price in parsed[blob]]
        rows += aggregate(daily, "min")
    log.info("skypilot: %d distinct files read", len(parsed))
    return rows
