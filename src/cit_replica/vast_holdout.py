"""E27: score the frozen Vast.ai rule for Ornn on the unseen days, once.

Rule fixed before the run: the mean of the 10th, median and 90th percentile price of
rented, verified GPUs, averaged over the publication date's own New York day. Primary
scale is 1 (no fitted number). Secondary scale is the median published/replica ratio over
the development days. No choice is made from the unseen days.
"""

import logging
from datetime import date, timedelta

import numpy as np

from cit_replica.ceiling import ORNN_LAST, VALUES, Daily, publication_pairs
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.smoothed import correlation
from cit_replica.vast_ornn import INDEXES
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
KEY = "rented=yes/verified=yes"


def scores(level: np.ndarray, published: Daily) -> tuple[float, float, int]:
    """Level error, one-day change correlation and days scored, skipping missing days."""
    days = sorted(published)
    at = {d: i for i, d in enumerate(days)}
    values = np.array([published[d] for d in days])
    valid = np.isfinite(level)
    error = float(np.sqrt(np.mean((level[valid] / values[valid] - 1) ** 2)))
    pairs = [(p, d) for p, d in publication_pairs(published) if valid[at[p]] and valid[at[d]]]
    x = np.array([np.log(level[at[d]] / level[at[p]]) for p, d in pairs])
    y = np.array([np.log(published[d] / published[p]) for p, d in pairs])
    return error, correlation(x, y), int(valid.sum())


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    first_unseen: date = ORNN_LAST + timedelta(1)
    for name, model in INDEXES.items():
        development = target(name)
        days = sorted(development)
        replica = mean3(model, KEY, days, 0, 24)
        ratio = np.array([development[d] for d in days]) / replica
        scale = float(np.nanmedian(ratio))
        unseen = {
            d: v
            for d, v in load_target(VALUES / "ornn_public.csv", name, "public").items()
            if d >= first_unseen
        }
        level = mean3(model, KEY, sorted(unseen), 0, 24)
        for label, factor in (("primary scale 1", 1.0), (f"development scale {scale:.4f}", scale)):
            error, corr, count = scores(level * factor, unseen)
            LOG.info("%s %s: %s..%s days %d/%d error %.4f corr %.3f", name, label,
                     min(unseen), max(unseen), count, len(unseen), error, corr)


if __name__ == "__main__":
    main()
