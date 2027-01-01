"""Silicon Data replica: provider mean, then a capped weighted sum plus one fitted constant.

Disclosed form: Index(t) = sum_j w_j (P_j(t) + a_j), at least 5 providers, w_j <= 20%.
With a fixed panel only c = sum_j w_j a_j is visible, so one constant stands for all
basis adjustments. Yesterday's published value is never an input of a replica.
"""

from __future__ import annotations

import datetime as dt
import itertools
import logging
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import lsq_linear

from cit_replica.sd_data import (
    HOLDOUT,
    PANEL_SOURCE,
    PRICES,
    SERIES,
    TRAIN,
    VALIDATION,
    Series,
    Window,
    panel_records,
    provider_means,
    published,
)

log = logging.getLogger(__name__)
Array = NDArray[np.float64]

CAP = 0.20
MIN_PROVIDERS = 5
# The index carries a silent provider for 30 days. Our archive has holes of up to 59 days in
# which the provider was not silent, so our own limit is longer.
CARRY_DAYS = 60


@dataclass(frozen=True)
class Panel:
    days: list[dt.date]
    providers: list[str]
    prices: Array  # days x providers, nan where unavailable


def build_panel(means: dict[str, Series], window: Window, carry: int = CARRY_DAYS,
                lag: int = 0) -> Panel:
    """Daily panel; the index of day t sees prices of day t - lag, carried up to `carry` days.

    Only previously observed prices are eligible.
    """
    if lag < 0:
        raise ValueError("negative lag")
    days = [window[0] + dt.timedelta(i) for i in range((window[1] - window[0]).days + 1)]
    names = sorted(means)
    prices = np.full((len(days), len(names)), np.nan)
    for j, name in enumerate(names):
        seen = sorted(means[name])
        position = -1
        for i, day in enumerate(days):
            target = day - dt.timedelta(lag)
            while position + 1 < len(seen) and seen[position + 1] <= target:
                position += 1
            if position >= 0 and (target - seen[position]).days <= carry:
                prices[i, j] = means[name][seen[position]]
    return Panel(days, names, prices)


def capped(weights: Array, cap: float = CAP) -> Array:
    """Scale to 1 with no weight above `cap`; the excess is spread over the others."""
    if weights.size * cap < 1 - 1e-12:
        raise ValueError(f"{weights.size} providers cannot satisfy a cap of {cap}")
    out = weights / weights.sum()
    fixed = np.zeros(out.size, dtype=bool)
    while (out > cap + 1e-12).any():
        fixed |= out > cap
        out[fixed] = cap
        free = ~fixed
        room = 1 - cap * fixed.sum()
        total = out[free].sum()
        out[free] = out[free] * room / total if total > 0 else room / free.sum()
    return out


def aggregate(panel: Panel, weights: Array, constant: float = 0.0, scale: float = 1.0) -> Array:
    """Tier 2. A missing provider's weight is redistributed equally; nan below 5 providers."""
    out = np.full(len(panel.days), np.nan)
    for i, row in enumerate(panel.prices):
        here = ~np.isnan(row)
        if here.sum() < MIN_PROVIDERS:
            continue
        w = weights[here] + weights[~here].sum() / here.sum()
        out[i] = scale * float(capped(w) @ row[here]) + constant
    return out


def fit_weights(x: Array, y: Array, low: float, high: float) -> tuple[Array, float]:
    """Least squares for y = x w + c with low <= w <= high and sum(w) = 1."""
    n = x.shape[1]
    centred_x, centred_y = x - x.mean(axis=0), y - y.mean()
    # A weak pull to equal weights decides only directions the data say nothing about;
    # the last row imposes the sum of 1.
    pull, exact = 1e-3 * np.sqrt(len(y)), 1e4
    design = np.vstack([centred_x, pull * np.eye(n), np.full((1, n), exact)])
    goal = np.concatenate([centred_y, np.full(n, pull / n), [exact]])
    w = lsq_linear(design, goal, bounds=(low, high), tol=1e-14).x
    return w, float(y.mean() - x.mean(axis=0) @ w)


def free_level_fit(x: Array, y: Array) -> Array:
    """Best nonnegative weights with a free constant and no cap: the most x can explain."""
    design = np.column_stack([x, np.ones(len(y))])
    lower = np.append(np.zeros(x.shape[1]), -np.inf)
    return lsq_linear(design, y, bounds=(lower, np.inf)).x


@dataclass(frozen=True)
class Score:
    days: int
    rmse_pct: float
    change_correlation: float
    change_days: int


def score(replica: Series, target: Series) -> Score:
    """RMSE of replica/published - 1, and Pearson correlation of one-day log changes."""
    days = sorted(d for d in target if d in replica and np.isfinite(replica[d]))
    if not days:
        return Score(0, float("nan"), float("nan"), 0)
    ratio = np.array([replica[d] / target[d] - 1 for d in days])
    step = dt.timedelta(1)
    both = set(days)
    changed = [d for d in days if d - step in both]
    a = np.array([np.log(replica[d] / replica[d - step]) for d in changed])
    b = np.array([np.log(target[d] / target[d - step]) for d in changed])
    flat = len(changed) < 2 or a.std() < 1e-12 or b.std() < 1e-12
    corr = float("nan") if flat else float(np.corrcoef(a, b)[0, 1])
    return Score(len(days), float(np.sqrt(np.mean(ratio**2)) * 100), corr, len(changed))


def carry_forward(target: Series) -> Series:
    """Baseline, not a replica: the latest published value before each day."""
    days = sorted(target)
    return {b: target[a] for a, b in itertools.pairwise(days)}


def rounding_ceiling(target: Series) -> float:
    """Correlation a perfect unrounded replica could reach, given 0.01 rounding."""
    days = sorted(target)
    change = np.diff([target[d] for d in days])
    noise = 2 * 0.01**2 / 12
    return float(np.sqrt(max(change.var() - noise, 0.0) / change.var()))


Model = Callable[[Array, Array], tuple[Array, float, float]]  # weights, constant, scale


def equal_raw(x: Array, y: Array) -> tuple[Array, float, float]:
    return np.full(x.shape[1], 1 / x.shape[1]), 0.0, 1.0


def equal_constant(x: Array, y: Array) -> tuple[Array, float, float]:
    return np.full(x.shape[1], 1 / x.shape[1]), float(np.mean(y - x.mean(axis=1))), 1.0


def equal_scale(x: Array, y: Array) -> tuple[Array, float, float]:
    mean = x.mean(axis=1)
    return np.full(x.shape[1], 1 / x.shape[1]), 0.0, float(mean @ y / (mean @ mean))


def near_equal(x: Array, y: Array) -> tuple[Array, float, float]:
    n = x.shape[1]
    w, c = fit_weights(x, y, 0.5 / n, min(CAP, 1.5 / n))
    return w, c, 1.0


def capped_free(x: Array, y: Array) -> tuple[Array, float, float]:
    w, c = fit_weights(x, y, 0.0, CAP)
    return w, c, 1.0


MODELS: dict[str, Model] = {
    "equal, raw": equal_raw, "equal + constant": equal_constant, "equal x scale": equal_scale,
    "near-equal + constant": near_equal, "0-20% weights + constant": capped_free}


def complete(panel: Panel, target: Series) -> tuple[Array, Array]:
    rows = [i for i, d in enumerate(panel.days)
            if d in target and not np.isnan(panel.prices[i]).any()]
    return panel.prices[rows], np.array([target[panel.days[i]] for i in rows])


def usable(means: dict[str, Series], window: Window, carry: int = CARRY_DAYS) -> dict[str, Series]:
    """Allow an initial archive gap up to carry days, then require continuous coverage."""
    panel = build_panel(means, window, carry)
    observed = np.isfinite(panel.prices)
    started = np.maximum.accumulate(observed, axis=0)
    keep = observed[:carry + 1].any(axis=0) & (observed == started).all(axis=0)
    return {name: means[name] for name, ok in zip(panel.providers, keep) if ok}


def run(series: str, fit_window: Window, test_window: Window, lags: tuple[int, ...] = (0, 1),
        models: dict[str, Model] | None = None,
        sources: dict[str, str] | None = None) -> list[tuple[str, int, Score, Score]]:
    """Fit on `fit_window`, score on both windows. The test values are used only to score."""
    means = provider_means(panel_records(SERIES[series], (fit_window[0], test_window[1]),
                                         PRICES, PANEL_SOURCE if sources is None else sources))
    means = usable(means, fit_window)
    fit_target, test_target = published(series, fit_window), published(series, test_window)
    log.info("%s panel: %s", series, sorted(means))
    out = []
    for lag in lags:
        fit_panel = build_panel(means, fit_window, lag=lag)
        test_panel = build_panel(means, test_window, lag=lag)
        x, y = complete(fit_panel, fit_target)
        for name, model in (models or MODELS).items():
            w, c, s = model(x, y)
            scores = [score(dict(zip(p.days, aggregate(p, w, c, s))), t)
                      for p, t in ((fit_panel, fit_target), (test_panel, test_target))]
            log.info("%s lag %d %s: %s constant %.3f", series, lag, name,
                     {k: round(float(v), 3) for k, v in zip(fit_panel.providers, w)}, c)
            out.append((name, lag, scores[0], scores[1]))
    last = fit_target[max(fit_target)]
    level = float(np.mean(list(fit_target.values())))
    for name, baseline in (("BASELINE carry-forward (yesterday's published)", None),
                           ("BASELINE last fit value held", last),
                           ("BASELINE mean of fit window", level)):
        pair = [score(carry_forward(t) if baseline is None else dict.fromkeys(t, baseline), t)
                for t in (fit_target, test_target)]
        out.append((name, 0, pair[0], pair[1]))
    return out


def show(series: str, rows: list[tuple[str, int, Score, Score]], label: str) -> None:
    print(f"\n{series} [{label}]")
    for name, lag, a, b in rows:
        print(f"  {name:47s} lag={lag} fit RMSE {a.rmse_pct:6.2f}% corr {a.change_correlation:+.2f} | "
              f"test RMSE {b.rmse_pct:6.2f}% corr {b.change_correlation:+.2f} (n={b.days})")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series in SERIES:
        show(series, run(series, TRAIN, VALIDATION), "fit train, test validation")


def final(choice: dict[str, tuple[str, int]]) -> None:
    """One holdout scoring per series, after the choice was recorded in SPEC.md."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, (name, lag) in choice.items():
        rows = run(series, (TRAIN[0], VALIDATION[1]), HOLDOUT, (lag,), {name: MODELS[name]})
        show(series, rows, "fit train+validation, test HOLDOUT")


if __name__ == "__main__":
    main()
