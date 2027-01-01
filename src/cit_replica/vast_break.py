"""E35: does the August-September break in published/Vast price show in a second history?

The second history is the public afhubbard snapshot set, which lists Vast.ai offers
(prices asked, not rented). For each Ornn series the script compares the median of
published/price before mid-August with the median after mid-September, once with the
500.farm rented history and once with the afhubbard offered history.
"""

import logging
from datetime import date
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from cit_replica.levels_ornn import target
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SNAPSHOTS = Path("private/raw/hf_afhubbard")
OUTPUT = Path("private/results/vast_break.txt")
# Ornn series -> (500.farm model, offer gpu_type, minimum GPU memory in GB)
SERIES = {
    "ORNNH100": ("H100_SXM", "H100", 0),
    "ORNNH200": ("H200", "H200", 0),
    "ORNNB200": ("B200", "B200", 0),
    "ORNNA100": ("A100_SXM4", "A100", 70),
}
BEFORE = (date(2026, 7, 1), date(2026, 8, 14))
AFTER = (date(2026, 9, 15), date(2026, 11, 5))


def offered(gpu_type: str, min_memory: int) -> dict[date, float]:
    """Daily median on-demand Vast.ai asking price for one GPU type."""
    prices: dict[date, list[float]] = {}
    columns = [
        "timestamp",
        "provider",
        "gpu_type",
        "gpu_memory_gb",
        "price_per_hour",
        "is_spot",
        "available",
    ]
    for path in sorted(SNAPSHOTS.glob("snapshot_2026*.parquet")):
        table = pq.read_table(path, columns=columns)
        for row in table.to_pylist():
            if (
                row["provider"] == "vastai"
                and row["gpu_type"] == gpu_type
                and row["available"]
                and not row["is_spot"]
                and row["price_per_hour"] is not None
                and (row["gpu_memory_gb"] or 0) >= min_memory
            ):
                day = row["timestamp"].date()
                prices.setdefault(day, []).append(row["price_per_hour"])
    return {day: float(np.median(values)) for day, values in prices.items()}


def shift(ratios: dict[date, float]) -> str:
    """Median ratio before and after the break, with day counts and the change."""
    medians = []
    counts = []
    spreads = []
    for first, last in (BEFORE, AFTER):
        values = [v for d, v in ratios.items() if first <= d <= last and np.isfinite(v)]
        if not values:
            return "no days in one period"
        medians.append(float(np.median(values)))
        counts.append(len(values))
        low, high = np.percentile(values, [25, 75])
        spreads.append(float((high - low) / medians[-1]))
    change = medians[1] / medians[0] - 1
    return (
        f"before {medians[0]:.3f} ({counts[0]}d) after {medians[1]:.3f} "
        f"({counts[1]}d) change {change:+.1%} "
        f"middle-half spread {spreads[0]:.1%}/{spreads[1]:.1%}"
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines = []
    for name, (model, gpu_type, min_memory) in SERIES.items():
        published = target(name)
        days = sorted(published)
        rented = mean3(model, KEY, days, 0, 24)
        rented_ratio = {d: published[d] / level for d, level in zip(days, rented)}
        asking = offered(gpu_type, min_memory)
        asking_ratio = {d: published[d] / asking[d] for d in days if d in asking}
        lines.append(f"{name} rented (500.farm): {shift(rented_ratio)}")
        lines.append(f"{name} offered (afhubbard): {shift(asking_ratio)}")
    text = "\n".join(lines)
    LOG.info(text)
    OUTPUT.write_text(text + "\n")


if __name__ == "__main__":
    main()
