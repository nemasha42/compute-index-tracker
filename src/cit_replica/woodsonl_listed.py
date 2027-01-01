"""E79: do the listed prices saved by woodsonl/gpu-pricing-tracker follow published indexes?

Rules fixed before scoring: each provider's daily price is the mean of its on-demand median
prices, carried up to 30 days; providers other than hyperscalers and Vast.ai are combined by
mean or median; one scale constant is fitted to 31 July and scored from 1 August.
"""

from __future__ import annotations

import csv
import datetime as dt
import logging
import statistics
from collections import defaultdict
from collections.abc import Callable, Iterable
from pathlib import Path

from cit_replica import sd_data
from cit_replica.sd_replica import score

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "private/raw/gh_trackers_20261230/woodsonl/data/observations.csv"
OUTPUT = ROOT / "private/results/woodsonl_listed.txt"
DESK = ROOT / "private/values/computedesk.csv"
EXCLUDED = frozenset({"aws", "azure", "gcp", "oracle", "oci", "vast.ai"})
BUILD_END = dt.date(2026, 7, 31)
FIRST, LAST = dt.date(2026, 2, 11), dt.date(2026, 10, 21)
CARRY_DAYS = 30
TARGETS = {
    "SDH100RT": "H100_SXM", "SDA100RT": "A100_SXM_80GB", "SDB200RT": "B200",
    "DESKH100": "H100_SXM", "DESKH200": "H200", "DESKB200": "B200",
}

Panel = dict[str, dict[dt.date, float]]


def provider_prices(rows: Iterable[dict[str, str]], model: str) -> Panel:
    """Mean on-demand price of one GPU model by provider and day."""
    cells: dict[tuple[str, dt.date], list[float]] = defaultdict(list)
    skipped = 0
    for row in rows:
        if (row["gpu_model"] != model or row["rental_type"] != "on_demand"
                or row["provider"] in EXCLUDED):
            continue
        try:
            day = dt.date.fromisoformat(row["date"])
            price = float(row["price_median_usd"])
        except ValueError:
            skipped += 1
            continue
        cells[row["provider"], day].append(price)
    if skipped:
        LOG.warning("%s unreadable rows skipped for %s", skipped, model)
    panel: Panel = defaultdict(dict)
    for (provider, day), prices in cells.items():
        panel[provider][day] = statistics.mean(prices)
    return dict(panel)


def combine(panel: Panel, how: Callable[[list[float]], float], first: dt.date,
            last: dt.date) -> dict[dt.date, float]:
    """One value a day from the latest price of each provider seen in the carry window."""
    out: dict[dt.date, float] = {}
    seen: dict[str, tuple[dt.date, float]] = {}
    day = first
    while day <= last:
        for provider, series in panel.items():
            if day in series:
                seen[provider] = (day, series[day])
        live = [price for when, price in seen.values() if (day - when).days <= CARRY_DAYS]
        if live:
            out[day] = how(live)
        day += dt.timedelta(1)
    return out


def desk_published(series: str) -> dict[dt.date, float]:
    with DESK.open(newline="") as handle:
        rows = csv.DictReader(line for line in handle if not line.startswith("#"))
        return {dt.date.fromisoformat(r["date"]): float(r["value"])
                for r in rows if r["series"] == series
                and FIRST <= dt.date.fromisoformat(r["date"]) <= LAST}


def evaluate(replica: dict[dt.date, float], target: dict[dt.date, float]) -> str:
    build = [d for d in target if d in replica and d <= BUILD_END]
    later = {d: v for d, v in target.items() if d > BUILD_END}
    if not build or not any(d in replica for d in later):
        return "not enough days"
    scale = statistics.mean(target[d] / replica[d] for d in build)
    result = score({d: v * scale for d, v in replica.items()}, later)
    return (f"scale {scale:.3f} | 1 Aug-21 Oct {result.rmse_pct:.2f}% / "
            f"{result.change_correlation:+.2f} ({result.days}d, {result.change_days} changes)")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with DATA.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    lines = []
    for series, model in TARGETS.items():
        target = (desk_published(series) if series.startswith("DESK")
                  else sd_data.published(series, (FIRST, LAST)))
        panel = provider_prices(rows, model)
        for name, how in (("mean", statistics.mean), ("median", statistics.median)):
            replica = combine(panel, how, FIRST, LAST)
            lines.append(f"{series} {name} of {len(panel)} providers: {evaluate(replica, target)}")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
