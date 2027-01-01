"""E47: does the gap between the Ornn replica and Ornn follow how busy the market is?

Replica: mean of the 10th, 50th and 90th percentile rented, verified Vast.ai price over
the publication date's own New York day. Busyness is the rented share of verified GPUs
in the same hours. log(published / replica) = a + b * log(share) is fitted on the first
part of the development days and scored on the rest, against a constant alone (b = 0).
Development days only.
"""

import logging
from datetime import timedelta

import numpy as np

from cit_replica.levels_ornn import target
from cit_replica.vast_ornn import INDEXES, STATISTICS, changes_score, window_mean
from cit_replica.vast_refine import load

LOG = logging.getLogger(__name__)
SPLITS = (0.4, 0.5, 0.6)


def fit(published: np.ndarray, level: np.ndarray, share: np.ndarray, cut: int,
        use_share: bool) -> tuple[np.ndarray, float]:
    """Return the fitted replica and b, using only days before `cut` for the fit."""
    ratio = np.log(published / level)
    x = np.log(share)
    ok = np.isfinite(ratio[:cut]) & np.isfinite(x[:cut])
    if use_share:
        b, a = np.polyfit(x[:cut][ok], ratio[:cut][ok], 1)
    else:
        a, b = ratio[:cut][ok].mean(), 0.0
    return level * np.exp(a + b * x), float(b)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, model in INDEXES.items():
        history = target(name)
        days = sorted(history)
        published = np.array([history[d] for d in days])
        parts = [load(model, s)["rented=yes/verified=yes"] for s in STATISTICS]
        price = {h: sum(p[h] for p in parts) / 3
                 for h in set(parts[0]) & set(parts[1]) & set(parts[2])}
        counts = load(model, "count")
        rented, free = counts["rented=yes/verified=yes"], counts["rented=no/verified=yes"]
        busy = {h: rented[h] / (rented[h] + free[h])
                for h in set(rented) & set(free) if rented[h] + free[h] > 0}
        next_days = [d + timedelta(1) for d in days]
        level = np.array([window_mean(price, d) for d in next_days])
        share = np.array([window_mean(busy, d) for d in next_days])
        share = np.where(share > 0, share, np.nan)
        LOG.info("%s: %s days, rented share from %.2f to %.2f", name, len(days),
                 np.nanmin(share), np.nanmax(share))
        for split in SPLITS:
            cut = int(len(days) * split)
            for label, use_share in (("constant", False), ("with share", True)):
                fitted, b = fit(published, level, share, cut, use_share)
                later = np.log(fitted[cut:] / published[cut:])
                error = float(np.sqrt(np.nanmean((np.exp(later) - 1) ** 2)))
                LOG.info("  split %.1f %-10s b %+.3f later error %.4f correlation %+.3f",
                         split, label, b, error,
                         changes_score(fitted, history, False, split))


if __name__ == "__main__":
    main()
