"""E19: is there one held price series whose changes line up with an index's changes?

Every (source, provider, term) series for the GPU is tried at lags of -2 to +2 days (a
negative lag means the price moves after the index). The best correlation is compared
with the best that the same search finds when the index changes are shifted in time.
The series is also chosen on the first half of the steps and scored on the second, and
that whole split procedure is repeated on shifted changes. A step on which a series has
no price is left out of its correlation, not counted as an unchanged price.
Development dates only.
"""

import csv
import logging
from collections import defaultdict
from datetime import date, timedelta

import numpy as np

from cit_replica import rules, sd_data
from cit_replica.ceiling import (
    FIRST,
    LAST,
    VALUES,
    Daily,
    desk_target,
    publication_pairs,
)

LOG = logging.getLogger(__name__)
FAMILIES = {"H100": ["SDH100RT", "DESKH100"], "A100": ["SDA100RT"],
            "H200": ["DESKH200"], "B200": ["SDB200RT", "DESKB200"]}
LAGS = (-2, -1, 0, 1, 2)
MIN_MOVES = 15
MIN_COVERED = 60
SHIFTS = 200


def load(gpu: str, lag: int = 0) -> dict[str, Daily]:
    """Daily mean price of every (source, provider, term) series.

    With lag 1 a price observed on a day is first usable the next day, for publishers
    whose assessment comes before the end of the UTC day.
    """
    groups: dict[tuple[str, date], list[float]] = defaultdict(list)
    skipped = 0
    with sd_data.PRICES.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if not row["gpu_model"].startswith(gpu):
                continue
            try:
                day = date.fromisoformat(row["observed_date"])
                price = float(row["usd_per_gpu_hour"])
            except ValueError:
                skipped += 1
                continue
            if FIRST - timedelta(rules.CARRY) <= day <= LAST and 0.05 < price < 100:
                groups[f"{row['source']}/{row['provider']}/{row['term']}", day].append(price)
    if skipped:
        LOG.warning("%s: %s unreadable rows", gpu, skipped)
    out: dict[str, Daily] = defaultdict(dict)
    for (name, day), prices in groups.items():
        out[name][day + timedelta(lag)] = float(np.mean(prices))
    return dict(out)


def changes(series: dict[str, Daily], pairs: list[tuple[date, date]]) -> tuple[list[str], np.ndarray]:
    """Log change of each carried series over each step at each lag; NaN where unpriced."""
    days = sorted({d - timedelta(lag) for p in pairs for d in p for lag in LAGS})
    values, present = rules.panel_matrix(series, days)
    at = {d: i for i, d in enumerate(days)}
    logs = np.log(np.where(present > 0, values, 1.0))
    columns = []
    for lag in LAGS:
        before = [at[p - timedelta(lag)] for p, _ in pairs]
        after = [at[d - timedelta(lag)] for _, d in pairs]
        both = present[after] * present[before] > 0
        columns.append(np.where(both, logs[after] - logs[before], np.nan))
    names = [f"{name} lag {lag:+d}" for lag in LAGS for name in series]
    return names, np.concatenate(columns, axis=1)


def eligible(x: np.ndarray, covered: int, moves: int) -> np.ndarray:
    """Columns priced on enough steps and changing often enough."""
    seen = np.isfinite(x)
    moved = np.abs(np.where(seen, x, 0.0)) > 1e-9
    return np.flatnonzero((seen.sum(axis=0) >= covered) & (moved.sum(axis=0) >= moves))


def correlations(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Correlation of each column with y over the steps where the column is priced."""
    seen = np.isfinite(x).astype(float)
    filled = np.where(seen > 0, x, 0.0)
    n = np.maximum(seen.sum(axis=0), 1)
    sx, sy = filled.sum(axis=0), seen.T @ y
    cov = filled.T @ y - sx * sy / n
    vx = (filled ** 2).sum(axis=0) - sx ** 2 / n
    vy = seen.T @ y ** 2 - sy ** 2 / n
    good = (vx > 1e-12) & (vy > 1e-12)
    return np.divide(cov, np.sqrt(np.where(good, vx * vy, 1.0)), out=np.zeros_like(cov), where=good)


def split_score(x: np.ndarray, y: np.ndarray, columns: np.ndarray) -> float:
    """Choose among the columns on the first half of the steps, score on the second."""
    half = len(y) // 2
    chosen = columns[int(np.argmax(correlations(x[:half, columns], y[:half])))]
    return float(correlations(x[half:, [chosen]], y[half:])[0])


def search(x: np.ndarray, y: np.ndarray,
           rng: np.random.Generator) -> tuple[int, float, float, float, float]:
    """(best column, its correlation, 95th percentile of shifted bests, second-half score,
    share of shifts whose second-half score is at least as high)."""
    full = eligible(x, MIN_COVERED, MIN_MOVES)
    early = eligible(x[:len(y) // 2], MIN_COVERED // 2, MIN_MOVES // 2)  # no later data used
    found = correlations(x[:, full], y)
    top = int(np.argmax(found))
    later = split_score(x, y, early)
    placebo, again = [], []
    for shift in rng.integers(30, len(y) - 30, SHIFTS):
        moved = np.roll(y, int(shift))
        placebo.append(correlations(x[:, full], moved).max())
        again.append(split_score(x, moved, early))
    share = float(np.mean(np.array(again) >= later))
    return int(full[top]), float(found[top]), float(np.quantile(placebo, 0.95)), later, share


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for gpu, targets in FAMILIES.items():
        series = load(gpu)
        for name in targets:
            target = (desk_target(name) if name.startswith("DESK")
                      else sd_data.published(name, (FIRST, LAST), VALUES))
            pairs = publication_pairs(target)
            names, x = changes(series, pairs)
            y = np.array([np.log(target[d] / target[p]) for p, d in pairs])
            _, value, placebo, later, share = search(x, y, np.random.default_rng(0))
            full = eligible(x, MIN_COVERED, MIN_MOVES)
            found = correlations(x[:, full], y)
            top = np.argsort(found)[::-1][:3]
            LOG.info("%s: %s series-lags, best %+.2f (shifted 95th %+.2f), chosen on first half "
                     "scores %+.2f on second (share of shifts as high %.3f); top: %s", name,
                     len(full), value, placebo, later, share,
                     "; ".join(f"{names[full[i]]} {found[i]:+.2f}" for i in top))


if __name__ == "__main__":
    main()
