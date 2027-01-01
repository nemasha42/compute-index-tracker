"""E96: is the Silicon Data index a fixed multiple of PriceIQ neocloud quarterly list medians?

Quarters Q1-Q3 2026 only: earlier history is outside the training window and Q4 holds December.
"""

from __future__ import annotations

import csv
import datetime as dt
import logging
from pathlib import Path
from statistics import median

from cit_replica.sd_data import SERIES, published

log = logging.getLogger(__name__)

PRICEIQ = Path("private/raw/silicondata_trial/priceiq_quarterly_neocloud_8q.csv")
QUARTERS = {
    "2026-Q1": (dt.date(2026, 1, 1), dt.date(2026, 3, 31)),
    "2026-Q2": (dt.date(2026, 4, 1), dt.date(2026, 6, 30)),
    "2026-Q3": (dt.date(2026, 7, 1), dt.date(2026, 9, 30)),
}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with PRICEIQ.open(newline="") as handle:
        rows = {r["quarter"]: r for r in csv.DictReader(l for l in handle if not l.startswith("#"))}
    if not set(QUARTERS) <= set(rows):
        raise ValueError(f"quarter labels not found, file has {sorted(rows)}")
    for series, gpu in SERIES.items():
        ratios: list[float] = []
        for label, window in QUARTERS.items():
            values = published(series, window)
            if not values:
                log.info("%s %s: no published values", series, label)
                continue
            ratios.append(median(values.values()) / float(rows[label][gpu]))
            log.info("%s %s: days=%d index/listed=%.3f", series, label, len(values), ratios[-1])
        if len(ratios) > 1:
            constant = median(ratios)
            errors = [constant / r - 1 for r in ratios]
            rmse = (sum(e * e for e in errors) / len(errors)) ** 0.5
            log.info("%s: quarters=%d RMSE with one constant=%.1f%%", series, len(ratios), 100 * rmse)


if __name__ == "__main__":
    main()
