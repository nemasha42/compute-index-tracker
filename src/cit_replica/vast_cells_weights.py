"""E84: in the E82 cell rule, does weighting cells by rented GPUs matter?

Same cells and 25/50/25 mix as E82, with cells weighted by rented GPUs, by the square root
of that number, or equally, and with one cell left out at a time. All days scored here had
been seen before; nothing is frozen or changed by this run.
"""

import datetime as dt
import logging

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import MIXES, PERIODS, SERIES, published, weighted
from cit_replica.vast_ornn import STATISTICS
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_weights.txt"
WEIGHTS = {"by rented GPUs": lambda c: c, "by square root": np.sqrt,
           "equal": lambda c: np.where(c > 0, 1.0, 0.0)}


def cells(model: str, days: list[dt.date]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    stats = {n: load(model, f"v2_{n}") for n in (*STATISTICS, "count")}
    out = {}
    for key in stats["median"]:
        if "rented=yes" not in key or "verified=yes" not in key:
            continue
        if not all(key in s for s in stats.values()):
            continue
        level = MIXES["25/50/25"]([window(stats[n][key], days, 0, 24) for n in STATISTICS])
        out[key] = (level, np.nan_to_num(window(stats["count"][key], days, 0, 24)))
    return out


def rules(model: str, days: list[dt.date]) -> dict[str, np.ndarray]:
    held = cells(model, days)
    levels = np.array([v[0] for v in held.values()])
    counts = np.array([v[1] for v in held.values()])
    out = {name: weighted(levels, scale(counts)) for name, scale in WEIGHTS.items()}
    for i, key in enumerate(held):
        rest = [j for j in range(len(held)) if j != i]
        label = "without " + key.replace("/rented=yes/verified=yes", "")
        out[label] = weighted(levels[rest], counts[rest])
    return out


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines = []
    for name, model in SERIES.items():
        history = published(name)
        for period, (first, last) in PERIODS.items():
            days = sorted(d for d in history if first <= d <= last)
            if not days or period.startswith("from"):
                continue
            part = {d: history[d] for d in days}
            for rule, values in rules(model, days).items():
                result = score(dict(zip(days, values, strict=True)), part)
                lines.append(f"{name} {period} {rule}: {result.rmse_pct:.2f}% / "
                             f"{result.change_correlation:+.2f} ({result.days}d)")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
