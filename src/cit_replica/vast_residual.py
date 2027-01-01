"""E39: do the Ornn replica's daily misses share a cause? (development days only)

The miss is published daily log change minus replica daily log change. The script
correlates misses between GPU series (a shared cause would be a common cut-off time or
method step) and with the replica's own change one day before and after (a timing
error would show there).
"""

import logging
from datetime import date
from itertools import combinations
from pathlib import Path

import numpy as np

from cit_replica.ceiling import publication_pairs
from cit_replica.levels_ornn import target
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SERIES = {"ORNNH100": "H100_SXM", "ORNNB200": "B200", "ORNNA100": "A100_SXM4"}
WEIGHTS = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)
OUTPUT = Path("private/results/vast_residual.txt")


def changes(model: str, name: str) -> tuple[dict[date, float], dict[date, float]]:
    """Daily replica log change and miss, keyed by the later publication date."""
    published = target(name)
    days = sorted(published)
    level = dict(zip(days, mean3(model, KEY, days, 0, 24), strict=True))
    replica: dict[date, float] = {}
    miss: dict[date, float] = {}
    for previous, day in publication_pairs(published):
        step = float(np.log(level[day] / level[previous]))
        if np.isfinite(step):
            replica[day] = step
            miss[day] = float(np.log(published[day] / published[previous])) - step
    return replica, miss


def paired(x: dict[date, float], y: dict[date, float], shift: int) -> tuple[float, int]:
    """Correlation of x on each day with y `shift` entries later in y's own dates."""
    days = sorted(y)
    later = {
        d: days[i + shift] for i, d in enumerate(days) if 0 <= i + shift < len(days)
    }
    pairs = [(x[d], y[later[d]]) for d in x if d in later]
    a, b = np.array(pairs).T
    return float(np.corrcoef(a, b)[0, 1]), len(pairs)


def lagged(model: str, name: str) -> list[str]:
    """Blend each day with the previous day's replica; weight chosen on the first half."""
    published = target(name)
    days = sorted(published)
    level = mean3(model, KEY, days, 0, 24)
    previous = np.concatenate([[np.nan], level[:-1]])
    half = len(days) // 2
    first = {d: published[d] for d in days[:half]}
    later = {d: published[d] for d in days[half:]}
    results = {}
    for weight in WEIGHTS:
        blended = level if weight == 0 else (1 - weight) * level + weight * previous
        results[weight] = (
            scores(blended[:half], first),
            scores(blended[half:], later),
        )
    chosen = min(results, key=lambda w: results[w][0][0])
    return [
        f"{name} previous-day weight {w:.1f}: first {a[0]:.4f}/{a[1]:.3f} "
        f"later {b[0]:.4f}/{b[1]:.3f}{' chosen' if w == chosen else ''}"
        for w, (a, b) in results.items()
    ]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    results = {name: changes(model, name) for name, model in SERIES.items()}
    lines = []
    for name, (replica, miss) in results.items():
        spread = float(np.std(list(miss.values())))
        lines.append(f"{name} daily miss spread {spread:.4f} over {len(miss)} days")
        for shift, label in ((-1, "day before"), (0, "same day"), (1, "day after")):
            value, count = paired(miss, replica, shift)
            lines.append(
                f"{name} miss vs replica change {label}: {value:+.3f} ({count})"
            )
        value, count = paired(miss, miss, 1)
        lines.append(f"{name} miss vs next day's miss: {value:+.3f} ({count})")
    for first, second in combinations(results, 2):
        value, count = paired(results[first][1], results[second][1], 0)
        lines.append(f"miss {first} vs {second}: {value:+.3f} ({count})")
    for name, model in SERIES.items():
        lines.extend(lagged(model, name))
    text = "\n".join(lines)
    LOG.info(text)
    OUTPUT.write_text(text + "\n")


if __name__ == "__main__":
    main()
