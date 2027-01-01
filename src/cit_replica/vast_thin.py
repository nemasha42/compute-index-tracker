"""E36: are the Ornn replica's misses caused by days with few rented machines?

Development days only. Reports the error by thirds of the rented, verified GPU count,
then tries a minimum-count rule (keep the previous replica value on a thin day), with
the minimum chosen on the first half of the days and scored on the second.
"""

import logging
from pathlib import Path

import numpy as np

from cit_replica.levels_ornn import target
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_ornn import INDEXES
from cit_replica.vast_refine import load, mean3, window

LOG = logging.getLogger(__name__)
MINIMUMS = (0, 8, 16, 32, 64, 96, 128)
OUTPUT = Path("private/results/vast_thin.txt")


def carry(level: np.ndarray, count: np.ndarray, minimum: int) -> np.ndarray:
    """Replace the level on days with too few machines by the last accepted level."""
    out = level.copy()
    for i in range(1, len(out)):
        if count[i] < minimum:
            out[i] = out[i - 1]
    return out


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines = []
    for name, model in INDEXES.items():
        published = target(name)
        days = sorted(published)
        level = mean3(model, KEY, days, 0, 24)
        count = window(load(model, "count")[KEY], days, 0, 24)
        values = np.array([published[d] for d in days])
        miss = np.abs(level / values - 1)
        low, high = np.nanpercentile(count, [100 / 3, 200 / 3])
        for label, mask in (
            ("few", count <= low),
            ("middle", (count > low) & (count <= high)),
            ("many", count > high),
        ):
            used = mask & np.isfinite(miss)
            lines.append(
                f"{name} {label}: median count {np.median(count[used]):.0f} "
                f"error {np.sqrt(np.mean(miss[used] ** 2)):.4f} days {used.sum()}"
            )
        for month in sorted({d.strftime("%Y-%m") for d in days}):
            picked = [i for i, d in enumerate(days) if d.strftime("%Y-%m") == month]
            error, corr, scored = scores(
                level[picked], {days[i]: values[i] for i in picked}
            )
            signed = np.nanmean(level[picked] / values[picked] - 1)
            lines.append(
                f"{name} {month}: median count {np.nanmedian(count[picked]):.0f} "
                f"error {error:.4f} corr {corr:.3f} replica high by {signed:+.4f} days {scored}"
            )
        half = len(days) // 2
        first = {d: published[d] for d in days[:half]}
        later = {d: published[d] for d in days[half:]}
        results = {}
        for minimum in MINIMUMS:
            candidate = carry(level, count, minimum)
            results[minimum] = (
                scores(candidate[:half], first),
                scores(candidate[half:], later),
                int(np.sum(count < minimum)),
            )
        chosen = min(results, key=lambda m: results[m][0][0])
        for minimum, (a, b, thin) in results.items():
            mark = " chosen" if minimum == chosen else ""
            lines.append(
                f"{name} minimum {minimum}: thin days {thin} first {a[0]:.4f}/{a[1]:.3f} "
                f"later {b[0]:.4f}/{b[1]:.3f}{mark}"
            )
    text = "\n".join(lines)
    LOG.info(text)
    OUTPUT.write_text(text + "\n")


if __name__ == "__main__":
    main()
