"""Compute Desk: tests that need only published values (and, for one test, raw list prices).

Run from the repository root:  .venv/bin/python -m cit_replica.desk_diagnostics
Prints derived statistics only, no index values.
"""

import csv
import datetime as dt
import math
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats  # type: ignore[import-untyped]

from cit_replica.desk_chain import (
    DAILY_CAP,
    SERIES,
    SMOOTHING_WEIGHT,
    Array,
    Published,
    cut_to_cents,
    four_decimals,
    invert_smoothing,
    publication_days,
    ratio_tolerance,
    read_values,
    weight_interval_from_cap_hit,
)

VALUES = Path("private/values")
RAW_PRICES = Path("private/raw/prices.csv")
HOLDOUT_START = dt.date(2026, 8, 1)
HYPERSCALERS = frozenset({"aws", "azure", "gcp", "oci", "oracle", "ibm", "google"})
MARKETPLACES = frozenset({"vast.ai", "shadeform", "clore", "akash", "primeintellect"})
DRAWS = 4000


def aligned(series: Published) -> Published:
    if not series.dates:
        return series
    dates = tuple(publication_days(series.dates))
    levels = dict(zip(series.dates, series.values))
    return Published(
        series.name,
        dates,
        np.array([levels.get(d, np.nan) for d in dates]),
        series.half_width,
    )


def log_steps(series: Published, weight: float = SMOOTHING_WEIGHT) -> Array:
    """Daily log change of the capped blend; element i belongs to dates[i + 2]."""
    return np.diff(np.log(invert_smoothing(aligned(series).values, weight)))


def winsorise(values: Array, share: float = 0.02) -> Array:
    low, high = np.nanquantile(values, [share, 1 - share])
    return np.asarray(np.clip(values, low, high))


def autocorrelation(values: Array, lag: int) -> float:
    centred = values - np.nanmean(values)
    if lag == 1:
        return cross_correlation(values, values, lag)
    return float(np.nansum(centred[lag:] * centred[:-lag]) / np.nansum(centred**2))


def cross_correlation(first: Array, second: Array, lag: int) -> float:
    """Correlation of first[t] with second[t - lag]; lag > 0 means `second` leads."""
    if lag > 0:
        first, second = first[lag:], second[:-lag]
    elif lag < 0:
        first, second = first[:lag], second[-lag:]
    valid = np.isfinite(first) & np.isfinite(second)
    return float(np.corrcoef(first[valid], second[valid])[0, 1])


def repeats(series: Published, weight: float) -> tuple[int, float]:
    """(days on which the capped blend equals the day before, number expected by chance).

    Chance level: density of small non-zero changes just outside the tolerance.
    """
    change = np.abs(np.diff(invert_smoothing(aligned(series).values, weight)))
    tolerance = 2 * series.half_width * (2 - weight) / weight
    band = 0.01
    near = int(((change >= tolerance) & (change < tolerance + band)).sum())
    return int((change < tolerance).sum()), near * tolerance / band


def cap_profile(series: Published, weight: float) -> tuple[float, int, int]:
    """(largest |change|, days within reading error of the cap, days clearly above it)."""
    blend = invert_smoothing(aligned(series).values, weight)
    change = np.abs(blend[1:] / blend[:-1] - 1)
    tolerance = ratio_tolerance(blend[:-1], series.half_width, weight)
    at_cap = int((np.abs(change - DAILY_CAP) <= tolerance).sum())
    return float(np.nanmax(change)), at_cap, int((change > DAILY_CAP + tolerance).sum())


def sign_flip_p(
    steps: list[Array], lag: int, rng: np.random.Generator
) -> tuple[float, float]:
    """Mean autocorrelation at `lag` over series and its one-sided (negative) p-value.

    Random signs remove serial correlation but keep each day's size, so busy and quiet
    periods are allowed for.
    """

    def pooled(sample: list[Array]) -> float:
        return float(
            np.mean([np.nansum(s[lag:] * s[:-lag]) / np.nansum(s**2) for s in sample])
        )

    centred = [s - np.nanmean(s) for s in steps]
    observed = pooled(centred)
    draws = [
        pooled([s * rng.choice([-1.0, 1.0], len(s)) for s in centred])
        for _ in range(DRAWS)
    ]
    return observed, (1 + sum(d <= observed for d in draws)) / (1 + DRAWS)


def common_days(first: Published, second: Published) -> tuple[Published, Published]:
    """Both series on the days they share."""
    shared = set(first.dates) & set(second.dates)

    def keep(series: Published) -> Published:
        index = [i for i, day in enumerate(series.dates) if day in shared]
        return Published(
            series.name,
            tuple(series.dates[i] for i in index),
            series.values[index],
            series.half_width,
        )

    return keep(first), keep(second)


def naive_errors(series: Published, start: dt.date) -> tuple[float, float]:
    """RMSE of two no-model baselines from `start`: yesterday's published value, and the
    last value before `start` held flat."""
    series = aligned(series)
    first = next(i for i, day in enumerate(series.dates) if day >= start)
    actual = series.values[first:]
    previous = series.values[first - 1 : -1]
    flat = series.values[first - 1]
    return (
        float(np.sqrt(np.nanmean((previous / actual - 1) ** 2))),
        float(np.sqrt(np.nanmean((flat / actual - 1) ** 2))),
    )


def neocloud_list_steps(family: str, path: Path = RAW_PRICES) -> dict[dt.date, float]:
    """Sum over neoclouds of log changes in each one's median on-demand list price, by day.

    A provider appearing or disappearing is not a change. One source only (skypilot),
    because mixing sources would create false changes.
    """
    prices: dict[str, dict[dt.date, list[float]]] = defaultdict(
        lambda: defaultdict(list)
    )
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            provider = row["provider"].lower()
            if (
                row["source"] != "skypilot"
                or row["term"] != "on_demand"
                or family not in row["gpu_model"]
                or provider in HYPERSCALERS
                or provider in MARKETPLACES
            ):
                continue
            prices[provider][dt.date.fromisoformat(row["observed_date"])].append(
                float(row["usd_per_gpu_hour"])
            )
    steps: dict[dt.date, float] = defaultdict(float)
    for by_day in prices.values():
        days = sorted(by_day)
        medians = [statistics.median(by_day[day]) for day in days]
        for i in range(1, len(days)):
            if days[i] - days[i - 1] != dt.timedelta(days=1):
                continue
            if medians[i] > 0 and medians[i - 1] > 0 and medians[i] != medians[i - 1]:
                steps[days[i]] += math.log(medians[i] / medians[i - 1])
    return dict(steps)


def list_event_response(
    series: Published,
    events: dict[dt.date, float],
    lag: int,
) -> tuple[int, float]:
    """(events matched, share where the capped blend moved the same way `lag` days later).

    An event on a non-publication day is assigned to the next publication day.
    """
    steps = log_steps(series)
    dates = aligned(series).dates[2:]
    agree: list[bool] = []
    for day, size in events.items():
        if size == 0 or day < dates[0]:
            continue
        index = next((i for i, d in enumerate(dates) if d >= day), None)
        if index is None or index + lag >= len(steps) or index + lag < 0:
            continue
        if not np.isfinite(steps[index + lag]):
            continue
        agree.append(bool(np.sign(steps[index + lag]) == np.sign(size)))
    return len(agree), float(np.mean(agree)) if agree else float("nan")


def main() -> None:
    rng = np.random.default_rng(20261229)
    long_raw = read_values(VALUES / "literature.csv")
    cents_raw = read_values(VALUES / "computedesk.csv")
    exact = {n: four_decimals(long_raw[n], n) for n in SERIES if n in long_raw}
    cents = {n: cut_to_cents(cents_raw[n], n) for n in SERIES}

    print(
        "T1 rounding and restatement: shared days, cut to cents agree, rounded to cents agree"
    )
    for name in exact:
        shared = sorted(set(long_raw[name]) & set(cents_raw[name]))
        whole = [round(cents_raw[name][d] * 100) for d in shared]
        cut = sum(
            math.floor(long_raw[name][d] * 100 + 1e-6) == w
            for d, w in zip(shared, whole)
        )
        near = sum(round(long_raw[name][d] * 100) == w for d, w in zip(shared, whole))
        print(f"  {name} {len(shared)} {cut} {near}")

    print(
        "T2 smoothing weight on today: max |dC/C|, at cap, above cap, acf1, repeats (chance)"
    )
    for name, series in exact.items():
        for weight in (0.2, 0.25, 0.3, 0.35, 0.5, 0.7):
            top, hits, above = cap_profile(series, weight)
            same, chance = repeats(series, weight)
            print(
                f"  {name} w={weight:.2f} {top:.4f} {hits} {above} "
                f"{autocorrelation(log_steps(series, weight), 1):+.2f} "
                f"{same} ({chance:.1f})"
            )

    print("T3 cap hits: date, gap in days, C/P[t-1]-1, weight interval, next day dC/C")
    for name, series in exact.items():
        series = aligned(series)
        blend = invert_smoothing(series.values)
        change = blend[1:] / blend[:-1] - 1
        tolerance = ratio_tolerance(blend[:-1], series.half_width)
        over = int((np.abs(blend / series.values[:-1] - 1) > DAILY_CAP + 0.001).sum())
        print(f"  {name}: days with |C/P[t-1]-1| above 10.1%: {over}")
        for hit in np.flatnonzero(np.abs(np.abs(change) - DAILY_CAP) <= tolerance):
            i = int(hit)
            t = i + 2
            low, high = weight_interval_from_cap_hit(
                series.values[t - 2 : t + 1], int(np.sign(change[i])), series.half_width
            )
            after = f"{change[i + 1]:+.4f}" if i + 1 < len(change) else "n/a"
            print(
                f"    {series.dates[t]} gap={(series.dates[t] - series.dates[t - 1]).days} "
                f"{blend[t - 1] / series.values[t - 1] - 1:+.4f} [{low:.4f}, {high:.4f}] {after}"
            )

    print("T4 cap out of sample (cents): max |dC/C|, clear violations")
    for name, series in cents.items():
        window = (
            series
            if name not in exact
            else series.between(dt.date(2026, 11, 25), dt.date.max)
        )
        top, hits, above = cap_profile(window, SMOOTHING_WEIGHT)
        print(
            f"  {name} n={len(window.values)} {top:.4f} above={above} compatible={hits}"
        )

    raw_steps = [log_steps(s) for s in exact.values()]
    print(
        "T5 14-day window echo: pooled autocorrelation by publication-day lag, p, rank in 2..40"
    )
    for label, steps in (
        ("raw", raw_steps),
        ("winsorised", [winsorise(s) for s in raw_steps]),
    ):
        profile = {
            k: float(np.mean([autocorrelation(s, k) for s in steps]))
            for k in range(2, 41)
        }
        for lag in (9, 10, 11, 14):
            observed, p = sign_flip_p(steps, lag, rng)
            rank = 1 + sum(v < profile[lag] for v in profile.values())
            each = " ".join(f"{autocorrelation(s, lag):+.2f}" for s in steps)
            print(
                f"  {label} lag {lag}: {observed:+.3f} p={p:.4f} rank {rank}/39 each {each}"
            )

    half = min(len(s) for s in raw_steps) // 2
    for label, steps in (
        ("first half", [s[:half] for s in raw_steps]),
        ("second half", [s[half:] for s in raw_steps]),
    ):
        observed, p = sign_flip_p(steps, 10, rng)
        print(f"  {label} lag 10: {observed:+.3f} p={p:.4f}")

    print("T6 weekly pattern: Kruskal-Wallis p for |dC| by weekday, acf of dC at lag 5")
    for name, series in exact.items():
        daily = log_steps(series)
        days = np.array([d.weekday() for d in aligned(series).dates[2:]])
        groups = [np.abs(daily[days == k]) for k in range(5)]
        p = float(stats.kruskal(*groups, nan_policy="omit").pvalue)
        medians = " ".join(f"{100 * np.nanmedian(g):.2f}" for g in groups)
        print(
            f"  {name} p={p:.3f} Mon-Fri median % {medians} "
            f"lag5 {autocorrelation(winsorise(daily), 5):+.2f}"
        )

    print("T7 days with an unchanged capped blend, before and from 2026-01-01")
    for name, series in exact.items():
        cut_day = dt.date(2026, 1, 1)
        early = repeats(
            series.between(dt.date.min, cut_day - dt.timedelta(1)), SMOOTHING_WEIGHT
        )
        late = repeats(series.between(cut_day, dt.date.max), SMOOTHING_WEIGHT)
        print(
            f"  {name} early {early[0]} ({early[1]:.1f}) late {late[0]} ({late[1]:.1f})"
        )

    print(
        "T8 one-day reversals: acf1 of dlogC, implied share of variance that reverses"
    )
    for name, series in exact.items():
        first = autocorrelation(log_steps(series), 1)
        print(f"  {name} {first:+.2f} {max(0.0, -2 * first):.2f}")

    print("T9 co-movement of dlogC, best shared precision; lag > 0: second leads")
    for i, first_name in enumerate(SERIES):
        for second_name in SERIES[i + 1 :]:
            source = exact if first_name in exact and second_name in exact else cents
            pair = common_days(source[first_name], source[second_name])
            a, b = (winsorise(log_steps(s)) for s in pair)
            by_lag = {k: cross_correlation(a, b, k) for k in range(-10, 11)}
            best = max(by_lag, key=lambda k: abs(by_lag[k]))
            limit = float(
                np.quantile(
                    [
                        max(
                            abs(
                                cross_correlation(
                                    a * rng.choice([-1.0, 1.0], len(a)), b, k
                                )
                            )
                            for k in range(-10, 11)
                        )
                        for _ in range(500)
                    ],
                    0.95,
                )
            )
            weekly = [np.diff(np.log(aligned(s).values[::5])) for s in pair]
            print(
                f"  {first_name} {second_name} n={len(a)} lag0 {by_lag[0]:+.2f} "
                f"strongest {by_lag[best]:+.2f} at {best:+d} (95% limit {limit:.2f}) "
                f"5-day published {cross_correlation(weekly[0], weekly[1], 0):+.2f}"
            )

    print("T10 baselines from the holdout start: yesterday's value, held flat")
    for name in SERIES:
        series = exact.get(name, cents[name])
        one, flat = naive_errors(series, HOLDOUT_START)
        print(f"  {name} {one:.4f} {flat:.4f}")

    print(
        "T11 neocloud on-demand list changes: events, share same direction at lag 0, 1, 2, -1"
    )
    for name, series in exact.items():
        events = neocloud_list_steps(name.removeprefix("DESK"))
        cells = [list_event_response(series, events, lag) for lag in (0, 1, 2, -1)]
        print(f"  {name} " + " ".join(f"{n}:{share:.2f}" for n, share in cells))

    print("T12 H100 factsheet version dates: |dlogC| percentile among all days")
    sizes = np.abs(log_steps(exact["DESKH100"]))
    for day in (dt.date(2025, 10, 9), dt.date(2026, 10, 13), dt.date(2026, 11, 3)):
        size = sizes[aligned(exact["DESKH100"]).dates[2:].index(day)]
        print(f"  {day} {100 * float((sizes[np.isfinite(sizes)] < size).mean()):.0f}")


if __name__ == "__main__":
    main()
