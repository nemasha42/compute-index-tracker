"""E60: average the three Vast.ai price levels with an exponent other than one.

A power mean with exponent k of the 10th, 50th and 90th percentile rented, verified price:
k = 1 is the plain mean of the E27 rule, k = 0.5 squares the mean of the square roots and so
gives the expensive tail less pull. Each day is D's own New York day. In-sample on
development days: k was noticed after Ornn values up to 2026-12-29 had been seen, so the
k = 0.5 rule is judged only on days from 2026-12-30 (see vast_forward).
"""

import logging
from datetime import date

import numpy as np

from cit_replica.levels_ornn import target
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
LEVELS = ("p10", "median", "p90")
EXPONENTS = (1.0, 0.75, 0.6, 0.5, 0.4, 0.25)
MIDDLE_HEAVY = (0.25, 0.5, 0.25)
PANELS = (("ORNNH100", "H100_SXM"), ("ORNNB200", "B200"), ("ORNNH200", "H200"))
FIRST = date(2025, 12, 15)
SWITCH = date(2026, 8, 1)


def power_mean(model: str, days: list[date], exponent: float) -> np.ndarray:
    parts = np.array([window(load(model, name)[KEY], days, 0, 24) for name in LEVELS])
    return (parts ** exponent).mean(axis=0) ** (1 / exponent)


def weighted_mean(model: str, days: list[date], weights: tuple[float, float, float]) -> np.ndarray:
    """Plain average of the three levels with the given weights (p10, median, p90)."""
    parts = np.array([window(load(model, name)[KEY], days, 0, 24) for name in LEVELS])
    return np.array(weights) @ parts


def score(level: np.ndarray, published: np.ndarray) -> str:
    valid = np.isfinite(level)
    if valid.sum() < 10:
        return "too few days"
    miss = level[valid] / published[valid] - 1
    change = np.corrcoef(np.diff(np.log(level[valid])), np.diff(np.log(published[valid])))[0, 1]
    return (f"error {np.sqrt(np.mean(miss ** 2)):.4f} bias {miss.mean():+.4f} "
            f"corr {change:.3f} days {valid.sum()}")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, model in PANELS:
        history = target(series)
        days = sorted(day for day in history if day >= FIRST)
        published = np.array([history[day] for day in days])
        spans = (("before August", np.array([day < SWITCH for day in days])),
                 ("from August", np.array([day >= SWITCH for day in days])))
        level = weighted_mean(model, days, MIDDLE_HEAVY)
        for label, mask in spans:
            LOG.info("%s weights 25/50/25 %s: %s", series, label,
                     score(level[mask], published[mask]))
        for exponent in EXPONENTS:
            level = power_mean(model, days, exponent)
            for label, mask in spans:
                LOG.info("%s k=%.2f %s: %s", series, exponent, label,
                         score(level[mask], published[mask]))


if __name__ == "__main__":
    main()
