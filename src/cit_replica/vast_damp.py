"""E52: is Ornn a damped or smoothed form of the Vast.ai rule? (development days only)

The replica's H100 moves were larger than Ornn's on later days. Two memory forms of the
rule are tried, neither reading Ornn prices: an exponential smooth of the rule with
factor lam, and damping toward the rule's own trailing 30-day mean with weight w on
today. Both numbers are chosen on the first part of the development days (lowest level
error) and scored on the rest. lam = 0 and w = 1 is the plain rule.
"""

import logging
from datetime import date, timedelta
from itertools import product
from pathlib import Path

import numpy as np

from cit_replica.levels_ornn import target
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_ornn import INDEXES
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
LAMS = [i / 20 for i in range(19)]
WEIGHTS = [i / 20 for i in range(4, 25)]
SPLITS = (0.4, 0.5, 0.6, 0.7)
TRAIL = 30
OUTPUT = Path("private/results/vast_damp.txt")


def damped(raw: np.ndarray, lam: float, weight: float) -> np.ndarray:
    """raw is daily on consecutive calendar days, NaN where the rule has no price."""
    smooth = np.full(len(raw), np.nan)
    state = np.nan
    for i, value in enumerate(np.log(raw)):
        if np.isfinite(value):
            state = value if not np.isfinite(state) else lam * state + (1 - lam) * value
            smooth[i] = state
    out = np.full(len(raw), np.nan)
    for i, value in enumerate(smooth):
        if np.isfinite(value):
            recent = smooth[max(0, i - TRAIL + 1):i + 1]
            anchor = float(np.mean(recent[np.isfinite(recent)]))
            out[i] = np.exp(anchor + weight * (value - anchor))
    return out


def report(name: str, model: str) -> list[str]:
    history = target(name)
    days = sorted(history)
    calendar: list[date] = [days[0] + timedelta(i - TRAIL)
                            for i in range((days[-1] - days[0]).days + TRAIL + 1)]
    position = {d: i for i, d in enumerate(calendar)}
    index = [position[d] for d in days]
    raw = mean3(model, KEY, calendar, 0, 24)
    levels = {(lam, w): damped(raw, lam, w)[index] for lam, w in product(LAMS, WEIGHTS)}
    lines = [f"{name} {days[0]}..{days[-1]} ({len(days)} days)"]
    for split in SPLITS:
        cut = int(len(days) * split)
        first = {d: history[d] for d in days[:cut]}
        later = {d: history[d] for d in days[cut:]}
        lam, w = min(levels, key=lambda k: scores(levels[k][:cut], first)[0])
        chosen = scores(levels[(lam, w)][cut:], later)
        plain = scores(levels[(0.0, 1.0)][cut:], later)
        lines.append(f"  split {split}: lam {lam:.2f} w {w:.2f} later error {chosen[0]:.4f} "
                     f"corr {chosen[1]:.3f} | plain {plain[0]:.4f} corr {plain[1]:.3f}")
    return lines


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines: list[str] = []
    for name, model in INDEXES.items():
        lines.extend(report(name, model))
    OUTPUT.write_text("\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
