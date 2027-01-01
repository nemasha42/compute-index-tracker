"""E55: do non-hyperscaler H200 list prices give SDH200_NEO, the H200 sub-index?

Rules are fixed before scoring, with no fitted scale: each provider's value on a day is its
mean on-demand H200 price per GPU, and the providers other than AWS, Azure, GCP and Oracle
are combined by their mean or median, per price source and with sources pooled. Ten
September days; the December value is a holdout day and is not read.
"""

import csv
import logging
import statistics
from collections import defaultdict
from datetime import date
from pathlib import Path

from cit_replica.sd_hyperscaler import FIRST, LAST, PRICES, PROVIDERS, published

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "private/results/sd_neocloud.txt"
MINIMUM_PROVIDERS = 5
POOLED = "pooled"

Panel = dict[str, dict[date, dict[str, float]]]


def load_panel(gpu: str = "H200") -> Panel:
    """Mean on-demand price of one GPU model by source, day and provider, hyperscalers left out."""
    cells: dict[tuple[str, date, str], list[float]] = defaultdict(list)
    skipped = 0
    first, last = FIRST.isoformat(), LAST.isoformat()
    with PRICES.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if (row["gpu_model"] != gpu or row["term"] != "on_demand"
                    or row["provider"] in PROVIDERS
                    or not first <= row["observed_date"] <= last):
                continue
            try:
                price = float(row["usd_per_gpu_hour"])
            except ValueError:
                skipped += 1
                continue
            day = date.fromisoformat(row["observed_date"])
            cells[row["source"], day, row["provider"]].append(price)
    LOG.info("%s unreadable price rows skipped", skipped)
    panel: Panel = defaultdict(lambda: defaultdict(dict))
    pooled: dict[tuple[date, str], list[float]] = defaultdict(list)
    for (source, day, provider), prices in cells.items():
        panel[source][day][provider] = statistics.mean(prices)
        pooled[day, provider].append(panel[source][day][provider])
    for (day, provider), prices in pooled.items():
        panel[POOLED][day][provider] = statistics.mean(prices)
    return panel


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    target = published("SDH200_NEO")
    panel = load_panel()
    lines = [f"SDH200_NEO days: {len(target)}, value {statistics.mean(target.values()):.2f}"]
    for source, days in sorted(panel.items()):
        for label, combine in (("mean", statistics.mean), ("median", statistics.median)):
            pairs = [(combine(days[day].values()), value) for day, value in target.items()
                     if len(days.get(day, {})) >= MINIMUM_PROVIDERS]
            if not pairs:
                lines.append(f"{source} {label}: fewer than {MINIMUM_PROVIDERS} providers")
                continue
            error = statistics.mean((e / v - 1) ** 2 for e, v in pairs) ** 0.5
            names = sorted({p for day in target for p in days.get(day, {})})
            lines.append(f"{source} {label}: days {len(pairs)}, value "
                         f"{statistics.mean(e for e, _ in pairs):.2f}, "
                         f"error {100 * error:.2f}%, providers {', '.join(names)}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("# individual research use\n" + "\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
