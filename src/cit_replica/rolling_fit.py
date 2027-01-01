"""E76: does refitting the level weights and scale on past values only track Ornn better?

For each calendar month the weights of p10, median and p90 and one scale are fitted on the
published values of the days before that month, then held for the whole month. No value of
the month being predicted is used. Days already seen; nothing frozen is changed.
"""

import logging
from datetime import date, timedelta

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
LEVELS = ("p10", "median", "p90")
FIRST_MONTH = date(2026, 3, 1)
# H200 history starts 2026-09-30, so its first month with a month of training is November.
SERIES = (
    ("ORNNH100", "H100_SXM", FIRST_MONTH),
    ("ORNNB200", "B200", FIRST_MONTH),
    ("ORNNH200", "H200", date(2026, 11, 1)),
)
LATE = date(2026, 8, 1)
STEPS = 20
GRID = tuple(
    (i / STEPS, j / STEPS, (STEPS - i - j) / STEPS)
    for i in range(STEPS + 1)
    for j in range(STEPS + 1 - i)
)
FIXED = {"plain mean": (1 / 3, 1 / 3, 1 / 3), "25/50/25": (0.25, 0.5, 0.25)}
TRAIN_DAYS = (30, 60, 90)


def fit(parts: np.ndarray, published: np.ndarray,
        grid: tuple[tuple[float, ...], ...]) -> tuple[np.ndarray, float]:
    """Weights from the grid and the scale that track the training days most steadily."""
    valid = np.isfinite(parts).all(axis=0) & np.isfinite(published)
    if not valid.any():
        raise ValueError("no usable training day")
    best: tuple[float, np.ndarray, float] | None = None
    for weights in grid:
        ratio = np.log(published[valid] / (np.array(weights) @ parts[:, valid]))
        spread = float(np.std(ratio))
        if best is None or spread < best[0]:
            best = (spread, np.array(weights), float(np.exp(np.mean(ratio))))
    return best[1], best[2]


def walk(parts: np.ndarray, published: np.ndarray, days: list[date], train: int,
         grid: tuple[tuple[float, ...], ...], first: date = FIRST_MONTH) -> np.ndarray:
    """Predict each month from `first` on with a fit on the `train` days before it."""
    out = np.full(len(days), np.nan)
    for start in sorted({d.replace(day=1) for d in days if d >= first}):
        past = [i for i, d in enumerate(days) if start - timedelta(train) <= d < start]
        now = [i for i, d in enumerate(days) if d.replace(day=1) == start]
        weights, scale = fit(parts[:, past], published[past], grid)
        out[now] = scale * (weights @ parts[:, now])
    return out


def score(label: str, level: np.ndarray, published: np.ndarray, days: list[date],
          start: date) -> None:
    """Log tracking error and daily-change correlation from `start` and from August."""
    for name, first in (("all", start), ("Aug-Dec", max(start, LATE))):
        chosen = np.array([d >= first for d in days])
        ratio = level[chosen] / published[chosen] - 1
        moves, index = (np.diff(x[chosen]) / x[chosen][:-1] for x in (level, published))
        valid = np.isfinite(moves) & np.isfinite(index)
        LOG.info(
            "  %-26s %s error %5.2f%% corr %.3f days %d",
            label, name, 100 * np.sqrt(np.nanmean(ratio**2)),
            np.corrcoef(moves[valid], index[valid])[0, 1], np.isfinite(ratio).sum(),
        )


def main() -> None:
    """Compare fixed and refitted rules on each Ornn series."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, model, start in SERIES:
        later = load_target(VALUES / "ornn_public.csv", series, "public")
        history: dict[date, float] = {**later, **target(series)}
        days = sorted(history)
        published = np.array([history[d] for d in days])
        parts = np.array([window(load(model, name)[KEY], days, 0, 24) for name in LEVELS])
        LOG.info("%s %s to %s", series, days[0], days[-1])
        score("plain mean, no scale", parts.mean(axis=0), published, days, start)
        roots = np.sqrt(parts).mean(axis=0) ** 2
        score("square-root mean, no scale", roots, published, days, start)
        score("square-root mean, scale 60", walk(roots[None, :], published, days, 60, ((1.0,),), start),
              published, days, start)
        for train in TRAIN_DAYS:
            for name, weights in FIXED.items():
                level = walk(parts, published, days, train, (weights,), start)
                score(f"{name}, scale {train}", level, published, days, start)
            score(f"fitted weights, {train}", walk(parts, published, days, train, GRID, start),
                  published, days, start)


if __name__ == "__main__":
    main()
