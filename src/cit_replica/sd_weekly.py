"""E1 follow-up: are Monday moves larger, and do they reverse or persist?

A move is the change between two consecutive calendar days. Persistence is the slope of the
following change (`horizon` days) on the move itself: 0 means it persists, -1 means it is
fully undone. Values are published to 0.01, and rounding alone creates apparent reversal, so
a slope corrected for rounding noise is given beside the raw one.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from cit_replica.sd_data import HOLDOUT, SERIES, TRAIN, VALIDATION, Series, published

Array = NDArray[np.float64]
ROUNDING_VARIANCE = 0.01**2 / 12
DAY = dt.timedelta(days=1)


@dataclass(frozen=True)
class Group:
    moves: int
    changed: int
    mean_abs_pct: float
    median_abs_pct: float
    mean_abs_pct_when_changed: float
    share_of_variance: float
    slope: float
    slope_corrected: float
    low: float
    high: float


def moves(values: Series) -> dict[dt.date, float]:
    """Dollar change on each day whose previous calendar day is also published."""
    return {day: values[day] - values[day - DAY] for day in sorted(values) if day - DAY in values}


def pairs(values: Series, days: list[dt.date], horizon: int) -> tuple[Array, Array]:
    """(move, following change over `horizon` days) for days where both exist."""
    rows = [(values[d] - values[d - DAY], values[d + horizon * DAY] - values[d])
            for d in days if d - DAY in values and d + horizon * DAY in values]
    table = np.array(rows, dtype=float).reshape(-1, 2)
    return table[:, 0], table[:, 1]


def persistence(move: Array, after: Array, noise: float = ROUNDING_VARIANCE) -> tuple[float, float]:
    """Slope through zero of `after` on `move`, raw and corrected for rounding noise.

    Rounding error e_t adds -E[e_t^2] to the covariance and 2 E[e_t^2] to the variance.
    """
    if move.size == 0 or not move.any():
        return float("nan"), float("nan")
    variance, covariance = float(np.mean(move**2)), float(np.mean(move * after))
    raw = covariance / variance
    corrected_variance = variance - 2 * noise
    # Where rounding is most of the variance the correction divides by almost nothing.
    reliable = corrected_variance > 0.2 * variance
    corrected = (covariance + noise) / corrected_variance if reliable else float("nan")
    return raw, corrected


def bootstrap(move: Array, after: Array, draws: int = 2000, seed: int = 7) -> tuple[float, float]:
    """95% interval of the corrected slope, resampling moves."""
    rng = np.random.default_rng(seed)
    slopes = []
    for _ in range(draws):
        pick = rng.integers(0, move.size, move.size)
        slopes.append(persistence(move[pick], after[pick])[1])
    if not np.isfinite(slopes).any():
        return float("nan"), float("nan")
    low, high = np.nanpercentile(slopes, [2.5, 97.5])
    return float(low), float(high)


def summarise(values: Series, weekdays: tuple[int, ...], horizon: int) -> Group:
    change = moves(values)
    chosen = [d for d in change if d.weekday() in weekdays]
    size = np.array([abs(change[d]) / values[d - DAY] * 100 for d in chosen])
    total = sum(v**2 for v in change.values())
    move, after = pairs(values, chosen, horizon)
    raw, corrected = persistence(move, after)
    low, high = bootstrap(move, after)
    active = size[size > 0]
    return Group(len(chosen), int(active.size), float(size.mean()), float(np.median(size)),
                 float(active.mean()) if active.size else 0.0,
                 sum(change[d] ** 2 for d in chosen) / total if total else float("nan"),
                 raw, corrected, low, high)


def permutation_p(values: Series, draws: int = 5000, seed: int = 11) -> float:
    """Chance of a Monday mean |move| this large if weekday labels were arbitrary."""
    change = moves(values)
    size = np.array([abs(v) for v in change.values()])
    monday = np.array([d.weekday() == 0 for d in change])
    observed = size[monday].mean()
    rng = np.random.default_rng(seed)
    hits = sum(size[rng.permutation(size.size)[: int(monday.sum())]].mean() >= observed
               for _ in range(draws))
    return (hits + 1) / (draws + 1)


def comovement(a: Series, b: Series, weekdays: tuple[int, ...]) -> tuple[float, int]:
    """Pearson correlation of same-day log changes of two indexes: high if one event moves both."""
    first, second = moves(a), moves(b)
    days = [d for d in first if d in second and d.weekday() in weekdays]
    x = np.array([np.log(a[d] / a[d - DAY]) for d in days])
    y = np.array([np.log(b[d] / b[d - DAY]) for d in days])
    if len(days) < 2 or x.std() < 1e-12 or y.std() < 1e-12:
        return float("nan"), len(days)
    return float(np.corrcoef(x, y)[0, 1]), len(days)


GROUPS: dict[str, tuple[int, ...]] = {
    "Monday": (0,), "Tue-Fri": (1, 2, 3, 4), "Sat-Sun": (5, 6), "Tue-Sun": (1, 2, 3, 4, 5, 6)}


def main() -> None:
    windows = {"train+validation": (TRAIN[0], VALIDATION[1]), "holdout": HOLDOUT}
    for name in SERIES:
        for label, window in windows.items():
            values = published(name, window)
            print(f"\n{name} [{label}] permutation p for Monday size: {permutation_p(values):.4f}")
            for group, weekdays in GROUPS.items():
                for horizon in (1, 6):
                    g = summarise(values, weekdays, horizon)
                    print(f"  {group:8s} h={horizon} n={g.moves:3d} changed={g.changed / g.moves:4.0%} "
                          f"mean|move|={g.mean_abs_pct:.2f}% median={g.median_abs_pct:.2f}% when changed={g.mean_abs_pct_when_changed:.2f}% "
                          f"variance share={g.share_of_variance:4.0%} slope={g.slope:+.2f} "
                          f"corrected={g.slope_corrected:+.2f} [{g.low:+.2f},{g.high:+.2f}]")
    for label, window in windows.items():
        tables = {name: published(name, window) for name in SERIES}
        for one, two in (("SDH100RT", "SDA100RT"), ("SDH100RT", "SDB200RT"), ("SDA100RT", "SDB200RT")):
            parts = [f"{group} {r:+.2f} (n={n})" for group in ("Monday", "Tue-Fri", "Sat-Sun")
                     for r, n in [comovement(tables[one], tables[two], GROUPS[group])]]
            print(f"same-day comovement {one}/{two} [{label}]: " + ", ".join(parts))


if __name__ == "__main__":
    main()
