"""E72: how much does each Vast.ai price level move the published Ornn value, by window?

Least squares of the published daily change on the three levels' daily changes, each in
dollars over the previous published value, so a plain mean of the levels would give one
third each. Diagnostic on days already seen; the frozen rules are not changed.
"""

import logging
from datetime import date

import numpy as np

from cit_replica.b200_signal import SPANS
from cit_replica.ceiling import VALUES
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
LEVELS = ("p10", "median", "p90")
BLOCK = 5
DRAWS = 2000
SEED = 73


def block_error(moves: np.ndarray, index: np.ndarray) -> float:
    """Standard error of the p90 weight from resampling blocks of consecutive changes (E73)."""
    rng = np.random.default_rng(SEED)
    count = len(index)
    draws = []
    for _ in range(DRAWS):
        starts = rng.integers(0, count - BLOCK + 1, size=count // BLOCK + 1)
        rows = (starts[:, None] + np.arange(BLOCK)).ravel()[:count]
        draws.append(np.linalg.lstsq(moves[rows], index[rows], rcond=None)[0][2])
    return float(np.std(draws))


def main() -> None:
    """Log the fitted weight of each level in every window for H100 and B200."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, model in (("ORNNH100", "H100_SXM"), ("ORNNB200", "B200")):
        later = load_target(VALUES / "ornn_public.csv", series, "public")
        history: dict[date, float] = {**later, **target(series)}
        for label, first, last in SPANS:
            days = sorted(day for day in history if first <= day <= last)
            published = np.array([history[day] for day in days])
            parts = np.array([window(load(model, name)[KEY], days, 0, 24) for name in LEVELS])
            moves = (np.diff(parts, axis=1) / published[:-1]).T
            index = np.diff(published) / published[:-1]
            valid = np.isfinite(moves).all(axis=1)
            weights = np.linalg.lstsq(moves[valid], index[valid], rcond=None)[0]
            LOG.info(
                "%s %s: p10 %.2f median %.2f p90 %.2f se %.2f (%d changes)",
                series, label, *weights, block_error(moves[valid], index[valid]), valid.sum(),
            )


if __name__ == "__main__":
    main()
