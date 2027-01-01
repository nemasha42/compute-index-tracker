"""E30: is the weaker unseen-day correlation of the frozen Vast.ai rule a worse fit or a calmer market?

Splits daily log changes into the published move and the replica's miss (replica change
minus published change), and compares the unseen days with every equally long stretch of
development days. Diagnosis only: nothing here changes the frozen rule.
"""

import logging
from datetime import timedelta

import numpy as np

from cit_replica.ceiling import ORNN_LAST, VALUES, Daily, publication_pairs
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.smoothed import correlation
from cit_replica.vast_holdout import KEY
from cit_replica.vast_ornn import INDEXES
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)


def changes(model: str, published: Daily) -> tuple[np.ndarray, np.ndarray]:
    """One-day log changes of replica and published, over days where both have a level."""
    days = sorted(published)
    level = dict(zip(days, mean3(model, KEY, days, 0, 24), strict=True))
    pairs = [(p, d) for p, d in publication_pairs(published)
             if np.isfinite(level[p]) and np.isfinite(level[d])]
    replica = np.array([np.log(level[d] / level[p]) for p, d in pairs])
    actual = np.array([np.log(published[d] / published[p]) for p, d in pairs])
    return replica, actual


def windows(replica: np.ndarray, actual: np.ndarray, size: int) -> np.ndarray:
    """(correlation, published move size, miss size) for every run of `size` changes."""
    rows = []
    for start in range(len(actual) - size + 1):
        x, y = replica[start:start + size], actual[start:start + size]
        rows.append((correlation(x, y), float(np.std(y)), float(np.std(x - y))))
    return np.array(rows)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, model in INDEXES.items():
        unseen = {d: v for d, v in load_target(VALUES / "ornn_public.csv", name, "public").items()
                  if d >= ORNN_LAST + timedelta(1)}
        x, y = changes(model, unseen)
        dev_x, dev_y = changes(model, dict(target(name)))
        rolling = windows(dev_x, dev_y, len(y))
        without = [correlation(np.delete(x, i), np.delete(y, i)) for i in range(len(y))]
        corr = correlation(x, y)
        LOG.info("%s unseen: %d changes, corr %.3f, published move %.2f%%, miss %.2f%%",
                 name, len(y), corr, 100 * np.std(y), 100 * np.std(x - y))
        LOG.info("  leaving out one change: corr %.3f to %.3f", min(without), max(without))
        LOG.info("  development stretches (%d): corr median %.3f, lowest %.3f, share below "
                 "unseen %.0f%%", len(rolling), np.median(rolling[:, 0]), rolling[:, 0].min(),
                 100 * np.mean(rolling[:, 0] < corr))
        LOG.info("  development published move median %.2f%%, miss median %.2f%%",
                 100 * np.median(rolling[:, 1]), 100 * np.median(rolling[:, 2]))


if __name__ == "__main__":
    main()
