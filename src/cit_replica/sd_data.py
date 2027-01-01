"""Silicon Data: published series (private) and the neocloud price panel used as input.

The windows below were fixed before any model was fitted. DECEMBER values exist in
private/values/silicondata.csv but are not loaded unless a caller asks for them by date.
"""

from __future__ import annotations

import csv
import datetime as dt
import logging
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger(__name__)

SERIES: dict[str, str] = {"SDH100RT": "H100", "SDA100RT": "A100", "SDB200RT": "B200"}
VALUES = Path("private/values")
PRICES = Path("private/raw/prices.csv")

# Restated history starts here (current vintage); nothing earlier is used.
TRAIN = (dt.date(2025, 12, 15), dt.date(2026, 7, 31))
VALIDATION = (dt.date(2026, 8, 1), dt.date(2026, 9, 15))
HOLDOUT = (dt.date(2026, 9, 16), dt.date(2026, 11, 30))
UNSPENT_FROM = dt.date(2026, 12, 1)

Series = dict[dt.date, float]
Window = tuple[dt.date, dt.date]


def _records(path: Path) -> Iterator[dict[str, str]]:
    """Rows of a values file; lines starting with # are labels."""
    with path.open(newline="") as handle:
        yield from csv.DictReader(line for line in handle if not line.startswith("#"))


def published(series: str, window: Window, folder: Path = VALUES) -> Series:
    """Published values inside `window` only: long export plus dated page captures."""
    out: Series = {}
    for name in ("literature.csv", "silicondata.csv"):
        for row in _records(folder / name):
            if row["series"] != series:
                continue
            method = row["method_of_reading"]
            if name == "literature.csv":
                if "basis-risk" not in row["source_url"]:
                    continue
            elif not method.startswith(("embedded chart data", "headline card")):
                continue
            day = dt.date.fromisoformat(row["date"])
            if not window[0] <= day <= window[1]:
                continue
            value = float(row["value"])
            if out.setdefault(day, value) != value:
                raise ValueError(f"{series} {day}: two different published values")
    return out


@dataclass(frozen=True)
class Record:
    day: dt.date
    provider: str
    model: str
    price: float


# One source per provider, so that a change of source never looks like a price change.
# Hyperscalers (aws, azure, gcp, oracle), marketplaces (vast.ai, hyperbolic, mithril, akash,
# clore, runpod community) and resellers' feeds (shadeform, primeintellect) are left out:
# the governance document excludes hyperscalers and aggregator feeds.
PANEL_SOURCE: dict[str, str] = {
    "lambda": "skypilot", "nebius": "skypilot", "runpod": "skypilot", "cudo": "skypilot",
    "scaleway": "skypilot", "seeweb": "skypilot", "paperspace": "skypilot", "do": "skypilot",
    "fluidstack": "skypilot", "ovhcloud": "skypilot", "scp": "skypilot",
    "verda": "hf_afhubbard", "vultr": "hf_afhubbard",
    "hyperstack": "medienor_wayback+medienor", "coreweave": "medienor_wayback+medienor",
    "crusoe": "medienor_wayback+medienor", "together": "medienor_wayback+medienor",
    "jarvislabs": "medienor_wayback+medienor",
}


def panel_records(gpu: str, window: Window, path: Path = PRICES,
                  sources: dict[str, str] | None = None) -> Iterable[Record]:
    """On-demand list prices of the panel providers for one GPU family, streamed."""
    chosen = PANEL_SOURCE if sources is None else sources
    skipped: Counter[str] = Counter()
    first, last = window[0].isoformat(), window[1].isoformat()
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if not (row["gpu_model"] or "").startswith(gpu) or row["term"] != "on_demand":
                continue
            if row["source"] not in chosen.get(row["provider"], "").split("+"):
                continue
            if not first <= row["observed_date"] <= last:
                continue
            try:
                price = float(row["usd_per_gpu_hour"])
                day = dt.date.fromisoformat(row["observed_date"])
            except (TypeError, ValueError):
                skipped["unreadable"] += 1
                continue
            if not 0.05 < price < 100:
                skipped["implausible price"] += 1
                continue
            yield Record(day, row["provider"], row["gpu_model"], price)
    if skipped:
        log.warning("%s: skipped %s", gpu, dict(skipped))


def provider_means(records: Iterable[Record]) -> dict[str, Series]:
    """Tier 1: simple mean of a provider's records on each day."""
    groups: dict[tuple[str, dt.date], list[float]] = defaultdict(list)
    for rec in records:
        groups[rec.provider, rec.day].append(rec.price)
    out: dict[str, Series] = defaultdict(dict)
    for (provider, day), prices in groups.items():
        out[provider][day] = sum(prices) / len(prices)
    return dict(out)
