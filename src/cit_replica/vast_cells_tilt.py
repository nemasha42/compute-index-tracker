"""E92: within each cell, should the cheap and dear prices carry unequal weight?

The E82 rule gives the 10th and 90th percentiles 0.25 each. Here the 90th gets 0.5 - a and
the 10th a, with the median kept at 0.5. a is chosen on 1 August to 26 November and scored
on later days.
"""

import logging
from datetime import date

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import KEY, PERIODS, SERIES, published, weighted
from cit_replica.vast_ornn import STATISTICS
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_tilt.txt"
LOWS = [i / 20 for i in range(11)]


def level(model: str, days: list[date], low: float) -> np.ndarray:
    stats = {n: load(model, f"v2_{n}") for n in (*STATISTICS, "count")}
    rented, verified = KEY.split("/")
    keys = [k for k in stats["median"]
            if rented in k and verified in k and all(k in s for s in stats.values())]
    parts = {n: np.array([window(stats[n][k], days, 0, 24) for k in keys]) for n in STATISTICS}
    p10, median, p90 = (parts[n] for n in STATISTICS)
    counts = np.array([window(stats["count"][k], days, 0, 24) for k in keys])
    return weighted(low * p10 + 0.5 * median + (0.5 - low) * p90, counts)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    early, late = list(PERIODS)[:2]
    lines = []
    for name, model in SERIES.items():
        history = published(name)
        results = {}
        for period in (early, late):
            first, last = PERIODS[period]
            days = sorted(d for d in history if first <= d <= last)
            part = {d: history[d] for d in days}
            results[period] = {
                a: score(dict(zip(days, level(model, days, a), strict=True)), part)
                for a in LOWS}
        best = min(LOWS, key=lambda a: results[early][a].rmse_pct)
        for label, low in (("equal tails", 0.25), (f"chosen low weight {best:.2f}", best)):
            lines.append(f"{name} {label}: " + "; ".join(
                f"{period} {results[period][low].rmse_pct:.2f}% / "
                f"{results[period][low].change_correlation:+.2f}" for period in (early, late)))
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
