"""E31: identifiability of the Vast.ai rule for Ornn: how many settings fit equally well?

Three grids, each scored over all development days with one fitted scale per setting:
the 48 named variants, weights on the three percentiles (steps of 0.05) and window
timing. A setting "fits equally well" as the best of its grid when the 95% block-bootstrap
interval of its extra squared error includes zero. The unseen days are not read.
"""

import logging

import numpy as np

from cit_replica.ceiling import Daily, publication_pairs
from cit_replica.levels_ornn import target
from cit_replica.smoothed import correlation
from cit_replica.vast_ornn import INDEXES, STATISTICS, candidates
from cit_replica.vast_refine import LENGTHS, OFFSETS, STEPS, load, window

LOG = logging.getLogger(__name__)
KEY = "rented=yes/verified=yes"
BLOCK, DRAWS, SEED = 14, 2000, 0


def equivalent(squared: np.ndarray) -> np.ndarray:
    """Mask of rows (settings x days) not clearly worse than the row with the lowest mean."""
    days = squared.shape[1]
    block = min(BLOCK, days)
    rng = np.random.default_rng(SEED)
    starts = rng.integers(0, days - block + 1, size=(DRAWS, -(-days // block)))
    picks = (starts[:, :, None] + np.arange(block)).reshape(DRAWS, -1)[:, :days]
    extra = squared - squared[np.argmin(squared.mean(axis=1))]
    lower = np.array([np.quantile(row[picks].mean(axis=1), 0.025) for row in extra])
    return lower <= 0


def judge(levels: dict[str, np.ndarray], history: Daily) -> dict[str, tuple[float, float]]:
    """(error, daily-change correlation) of every setting that fits as well as the best."""
    days = sorted(history)
    at = {d: i for i, d in enumerate(days)}
    published = np.array([history[d] for d in days])
    stack = np.array(list(levels.values()))
    common = np.isfinite(stack).all(axis=0)
    ratio = np.log(published[common] / stack[:, common])
    scaled = stack * np.exp(ratio.mean(axis=1))[:, None]
    squared = (scaled[:, common] / published[common] - 1) ** 2
    pairs = [(at[p], at[d]) for p, d in publication_pairs(history) if common[at[p]] and common[at[d]]]
    before, after = np.array(pairs).T
    moves = np.log(published[after] / published[before])
    out = {}
    for name, keep, level, errors in zip(levels, equivalent(squared), stack, squared, strict=True):
        if keep:
            out[name] = (float(np.sqrt(errors.mean())),
                         correlation(np.log(level[after] / level[before]), moves))
    return out


def grids(model: str, history: Daily) -> dict[str, dict[str, np.ndarray]]:
    days = sorted(history)
    stored = {n: load(model, n)[KEY] for n in STATISTICS}
    parts = [window(stored[n], days, 0, 24) for n in STATISTICS]
    weights = {}
    for i in range(STEPS + 1):
        for j in range(STEPS + 1 - i):
            w = (i / STEPS, j / STEPS, (STEPS - i - j) / STEPS)
            weights["/".join(f"{v:.2f}" for v in w)] = sum(
                v * p for v, p in zip(w, parts, strict=True))
    timing = {}
    for length in LENGTHS:
        for offset in OFFSETS:
            level = sum(window(stored[n], days, offset, length) for n in STATISTICS) / 3
            if np.isfinite(level).mean() >= 0.9:
                timing[f"{offset:+d}h/{length}h"] = level
    return {"named variants": candidates(model, days), "percentile weights": weights,
            "window offset/length": timing}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, model in INDEXES.items():
        history = target(name)
        for label, levels in grids(model, history).items():
            kept = judge(levels, history)
            errors, corrs = zip(*kept.values(), strict=True)
            LOG.info("%s %s: %d of %d fit equally well; error %.4f to %.4f, corr %.3f to %.3f",
                     name, label, len(kept), len(levels), min(errors), max(errors),
                     min(corrs), max(corrs))
            if label == "percentile weights":
                table = np.array([[float(v) for v in k.split("/")] for k in kept])
                LOG.info("  weight ranges p10 %.2f-%.2f, median %.2f-%.2f, p90 %.2f-%.2f",
                         *[f(table[:, i]) for i in range(3) for f in (np.min, np.max)])
            else:
                LOG.info("  %s", "; ".join(list(kept)[:40]))


if __name__ == "__main__":
    main()
