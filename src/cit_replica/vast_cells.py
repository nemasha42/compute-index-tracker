"""E82: does the cell-weighted rule of E62 hold on days after those it was picked on?

The rule: in each cell of rented, verified Vast.ai GPUs (data-centre or not, GPUs per
machine) take the mean of the 10th, 50th and 90th percentile price over the date's New York
day, then weight the cells by the GPUs rented. E62 picked it out on days up to 26 November.
The other two level mixes are the ones frozen in E60. The frozen candidate is the 25/50/25
mix inside cells, scored on days from 30 December.
"""

import csv
import datetime as dt
import logging
from collections.abc import Callable, Sequence

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.levels_ornn import target
from cit_replica.sd_replica import score
from cit_replica.vast_ornn import STATISTICS
from cit_replica.vast_refine import load, mean3, window

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells.txt"
SERIES = {"ORNNH100": "H100_SXM", "ORNNH200": "H200", "ORNNB200": "B200"}
PERIODS = {"1 Aug-26 Nov (chosen on)": (dt.date(2026, 8, 1), dt.date(2026, 11, 26)),
           "27 Nov-29 Dec (seen before)": (dt.date(2026, 11, 27), dt.date(2026, 12, 29)),
           "from 30 Dec (frozen)": (dt.date(2026, 12, 30), dt.date(2027, 12, 31))}
MIXES: dict[str, Callable[[Sequence[np.ndarray]], np.ndarray]] = {
    "plain": lambda p: (p[0] + p[1] + p[2]) / 3,
    "square-root": lambda p: (sum(np.sqrt(x) for x in p) / 3) ** 2,
    "25/50/25": lambda p: 0.25 * p[0] + 0.5 * p[1] + 0.25 * p[2],
}
KEY = "rented=yes/verified=yes"


def weighted(levels: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """Count-weighted mean over cells (rows) for each day, ignoring cells with no price."""
    usable = np.where(np.isfinite(levels), np.nan_to_num(counts), 0.0)
    total = usable.sum(axis=0)
    summed = (np.nan_to_num(levels) * usable).sum(axis=0)
    return np.where(total > 0, summed / np.where(total > 0, total, 1.0), np.nan)


def published(name: str) -> dict[dt.date, float]:
    out = dict(target(name))
    for file in ("ornn_public.csv", "ornn_forward.csv"):
        with (VALUES / file).open(newline="") as handle:
            for row in csv.DictReader(handle):
                if row["series"] != name:
                    continue
                try:
                    day, value = dt.date.fromisoformat(row["date"]), float(row["value"])
                except ValueError:
                    LOG.warning("unreadable value row in %s: %s", file, row)
                    continue
                out.setdefault(day, value)
    return out


def cell_level(model: str, days: list[dt.date], mix: str = "plain") -> np.ndarray:
    stats = {n: load(model, f"v2_{n}") for n in (*STATISTICS, "count")}
    keys = [k for k in stats["median"]
            if "rented=yes" in k and "verified=yes" in k and all(k in s for s in stats.values())]
    levels = np.array([MIXES[mix]([window(stats[n][k], days, 0, 24) for n in STATISTICS])
                       for k in keys])
    counts = np.array([window(stats["count"][k], days, 0, 24) for k in keys])
    return weighted(levels, counts)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines = []
    for name, model in SERIES.items():
        history = published(name)
        for period, (first, last) in PERIODS.items():
            days = sorted(d for d in history if first <= d <= last)
            if not days:
                lines.append(f"{name} {period}: no published values yet")
                continue
            part = {d: history[d] for d in days}
            rules = {"no cells, plain": mean3(model, KEY, days, 0, 24),
                     **{f"cells, {m}": cell_level(model, days, m) for m in MIXES}}
            for rule, values in rules.items():
                result = score(dict(zip(days, values, strict=True)), part)
                lines.append(f"{name} {period} {rule}: {result.rmse_pct:.2f}% / "
                             f"{result.change_correlation:+.2f} ({result.days}d)")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
