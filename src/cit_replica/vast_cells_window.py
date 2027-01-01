"""E89: does the E82 cell rule fit Ornn better with a day that ends some hours early?

The day's window is moved back by whole hours. The shift is chosen on 1 August to
26 November (lowest level error) and then scored on the later, already seen days.
"""

import logging

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import KEY, MIXES, PERIODS, SERIES, published, weighted
from cit_replica.vast_ornn import STATISTICS
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_window.txt"
SHIFTS = range(-10, 1)


def shifted_level(model: str, days: list, shift: int) -> np.ndarray:
    """The 25/50/25 cell rule over the window from hour shift to hour shift + 24."""
    stats = {n: load(model, f"v2_{n}") for n in (*STATISTICS, "count")}
    rented, verified = KEY.split("/")
    keys = [k for k in stats["median"]
            if rented in k and verified in k and all(k in s for s in stats.values())]
    levels = np.array([MIXES["25/50/25"](
        [window(stats[n][k], days, shift, shift + 24) for n in STATISTICS]) for k in keys])
    counts = np.array([window(stats["count"][k], days, shift, shift + 24) for k in keys])
    return weighted(levels, counts)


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
                s: score(dict(zip(days, shifted_level(model, days, s), strict=True)), part)
                for s in SHIFTS}
        best = min(SHIFTS, key=lambda s: results[early][s].rmse_pct)
        for label, shift in (("unshifted", 0), (f"chosen shift {best:+d}h", best)):
            lines.append(f"{name} {label}: " + "; ".join(
                f"{period} {results[period][shift].rmse_pct:.2f}% / "
                f"{results[period][shift].change_correlation:+.2f}" for period in (early, late)))
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
