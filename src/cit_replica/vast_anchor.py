"""E38: how much of the Ornn replica's error is slow level drift?

A diagnostic, not a replica: each day the frozen rule is rescaled by the median
published/replica ratio of earlier days, so it uses published values. It is compared
with simply repeating yesterday's published value. Development days only; the number
of earlier days is chosen on the first half and scored on the second.
"""

import logging
from pathlib import Path

import numpy as np

from cit_replica.levels_ornn import target
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_ornn import INDEXES
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SPANS = (1, 3, 7, 14, 30)
OUTPUT = Path("private/results/vast_anchor.txt")


def anchored(level: np.ndarray, values: np.ndarray, span: int) -> np.ndarray:
    """Rescale each day by the median ratio over the `span` days before it."""
    ratio = values / level
    out = np.full(len(level), np.nan)
    for i in range(1, len(level)):
        earlier = ratio[max(0, i - span) : i]
        if np.isfinite(earlier).any():
            out[i] = level[i] * np.nanmedian(earlier)
    return out


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines = []
    for name, model in INDEXES.items():
        published = target(name)
        days = sorted(published)
        values = np.array([published[d] for d in days])
        level = mean3(model, KEY, days, 0, 24)
        half = len(days) // 2
        halves = [
            (slice(0, half), {d: published[d] for d in days[:half]}),
            (slice(half, None), {d: published[d] for d in days[half:]}),
        ]
        yesterday = np.concatenate([[np.nan], values[:-1]])
        candidates = {"frozen rule": level, "yesterday's published": yesterday}
        candidates.update(
            {f"rule rescaled on {k} days": anchored(level, values, k) for k in SPANS}
        )
        results = {
            label: [scores(series[part], history) for part, history in halves]
            for label, series in candidates.items()
        }
        chosen = min(
            (label for label in results if "rescaled" in label),
            key=lambda label: results[label][0][0],
        )
        for label, (first, later) in results.items():
            mark = " chosen" if label == chosen else ""
            lines.append(
                f"{name} {label}: first {first[0]:.4f}/{first[1]:.3f} "
                f"later {later[0]:.4f}/{later[1]:.3f}{mark}"
            )
    text = "\n".join(lines)
    LOG.info(text)
    OUTPUT.write_text(text + "\n")


if __name__ == "__main__":
    main()
