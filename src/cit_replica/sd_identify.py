"""What the published Silicon Data series can and cannot tell about weights and adjustments.

Run on the training window only. Three questions: how many independent directions the input
prices span, how far each weight can move before the fit gets visibly worse, and how much of
the index's daily variance falls on days when any input price changed.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import lsq_linear

from cit_replica.sd_data import (
    PRICES,
    SERIES,
    TRAIN,
    Series,
    panel_records,
    provider_means,
    published,
)
from cit_replica.sd_replica import (
    CAP,
    Panel,
    build_panel,
    complete,
    free_level_fit,
    rounding_ceiling,
    usable,
)

Array = NDArray[np.float64]
DAY = dt.timedelta(days=1)


def effective_rank(x: Array, share: float = 0.99) -> int:
    """Directions needed to carry `share` of the variance of the input prices."""
    variance = np.linalg.svd(x - x.mean(axis=0), compute_uv=False) ** 2
    if variance.sum() == 0:
        return 0
    return int(np.searchsorted(np.cumsum(variance) / variance.sum(), share) + 1)


def best_rmse(x: Array, y: Array, cap: float = CAP, fixed: tuple[int, float] | None = None) -> float:
    """Smallest in-sample RMSE in dollars, weights 0..cap summing to 1, free constant."""
    centred_x, centred_y = x - x.mean(axis=0), y - y.mean()
    low, high = np.zeros(x.shape[1]), np.full(x.shape[1], cap)
    if fixed is not None:
        low[fixed[0]], high[fixed[0]] = fixed[1] - 1e-9, fixed[1] + 1e-9
    exact = 1e4
    design = np.vstack([centred_x, np.full((1, x.shape[1]), exact)])
    w = lsq_linear(design, np.append(centred_y, exact), bounds=(low, high), tol=1e-14).x
    return float(np.sqrt(np.mean((centred_y - centred_x @ w) ** 2)))


def weight_range(x: Array, y: Array, provider: int, slack: float = 1.05,
                 steps: int = 21) -> tuple[float, float]:
    """Weights of one provider whose best fit is within `slack` of the overall best."""
    limit = best_rmse(x, y) * slack
    grid = np.linspace(0, CAP, steps)
    fine = [g for g in grid if best_rmse(x, y, fixed=(provider, float(g))) <= limit]
    return (float(fine[0]), float(fine[-1])) if fine else (float("nan"), float("nan"))


def oracle_level_rmse(panel: Panel, target: Series, block: int) -> float:
    """In-sample RMSE (%) if the constant were known afresh for every `block` days.

    Not a replica: the constant is read from the published values. It bounds what a perfect
    model of an adjustment recalibrated every `block` days could gain at equal weights.
    """
    mean = panel.prices.mean(axis=1)
    groups: dict[int, list[tuple[float, float]]] = {}
    for i, day in enumerate(panel.days):
        if day in target and np.isfinite(mean[i]):
            groups.setdefault(i // block, []).append((float(mean[i]), target[day]))
    errors: list[float] = []
    for rows in groups.values():
        x, y = np.array(rows).T
        errors.extend((x + (y - x).mean()) / y - 1)
    return float(np.sqrt(np.mean(np.square(errors))) * 100)


@dataclass(frozen=True)
class Coverage:
    days: int
    index_changed: int
    input_changed: int
    variance_on_input_days: float


def coverage(panel: Panel, target: Series, reach: int = 1) -> Coverage:
    """Share of the index's daily variance within `reach` days after an input price change."""
    moved = {panel.days[i] for i in range(1, len(panel.days))
             if np.nansum(np.abs(panel.prices[i] - panel.prices[i - 1])) > 1e-9}
    near = {day + k * DAY for day in moved for k in range(reach + 1)}
    change = {d: target[d] - target[d - DAY] for d in target if d - DAY in target}
    total = sum(v**2 for v in change.values())
    return Coverage(len(change), sum(v != 0 for v in change.values()),
                    sum(d in near for d in change),
                    sum(v**2 for d, v in change.items() if d in near) / total)


def lagged_correlation(panel: Panel, target: Series, lag: int) -> float:
    """Correlation of the index change with the equal-weight input change `lag` days earlier."""
    mean = dict(zip(panel.days, panel.prices.mean(axis=1)))
    rows = [(np.log(target[d] / target[d - DAY]), np.log(mean[d - lag * DAY] / mean[d - (lag + 1) * DAY]))
            for d in target if d - DAY in target and d - lag * DAY in mean
            and d - (lag + 1) * DAY in mean]
    valid = [row for row in rows if np.isfinite(row).all()]
    if len(valid) < 2:
        return float("nan")
    a, b = np.array(valid).T
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")


def events(panel: Panel, target: Series, least: float = 0.01) -> list[tuple[str, dt.date, float, float]]:
    """(provider, day, price change %, index change % from the day before to 2 days after)."""
    out = []
    for j, name in enumerate(panel.providers):
        for i in range(1, len(panel.days)):
            before, now, day = panel.prices[i - 1, j], panel.prices[i, j], panel.days[i]
            if not np.isfinite(now + before) or abs(now / before - 1) < least:
                continue
            if day - DAY in target and day + 2 * DAY in target:
                out.append((name, day, 100 * (now / before - 1),
                            100 * (target[day + 2 * DAY] / target[day - DAY] - 1)))
    return out


def main() -> None:
    for series, gpu in SERIES.items():
        target = published(series, TRAIN)
        means = usable(provider_means(panel_records(gpu, TRAIN, PRICES)), TRAIN)
        panel = build_panel(means, TRAIN)
        x, y = complete(panel, target)
        c = coverage(panel, target)
        w = free_level_fit(x, y)
        bound = np.sqrt(np.mean((np.column_stack([x, np.ones(len(y))]) @ w / y - 1) ** 2)) * 100
        print(f"\n{series}: {x.shape[1]} providers, {int((np.ptp(x, axis=0) > 1e-9).sum())} ever reprice, "
              f"effective rank {effective_rank(x)}")
        print(f"  index changed on {c.index_changed}/{c.days} days; day of or after an input change "
              f"{c.input_changed}/{c.days}, holding {c.variance_on_input_days:.0%} of daily variance")
        print(f"  best in-sample RMSE with any nonnegative weights {bound:.2f}%; "
              f"rounding ceiling on correlation {rounding_ceiling(target):.3f}")
        print("  equal weights, constant known afresh every N days (bound, not a replica):",
              {n: round(oracle_level_rmse(panel, target, n), 2) for n in (len(panel.days), 91, 28, 7)})
        print("  corr with equal-weight input change by lag:",
              {k: round(lagged_correlation(panel, target, k), 2) for k in range(-3, 8)})
        for j, name in enumerate(panel.providers):
            low, high = weight_range(x, y, j)
            print(f"  weight range within 5% of best fit: {name:12s} {low:.2f}..{high:.2f}")
        for name, day, price, index in events(panel, target):
            print(f"  event {day:%m-%d} {name:12s} price {price:+6.1f}%  index -1..+2 days {index:+5.1f}%")


if __name__ == "__main__":
    main()
