"""Do prices that move every day (marketplaces, spot, reseller feeds) explain the index?

For each candidate series the change over `span` days is correlated with the index change at
lags 0-7. Many lags and candidates are searched, so the largest correlation is compared with
the largest found after shifting the index in time (a circular shift keeps its own rhythm).
"""

from __future__ import annotations

import csv
import datetime as dt
import itertools
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np
from numpy.typing import NDArray

from cit_replica.sd_data import PRICES, SERIES, TRAIN, Series, Window, published

Array = NDArray[np.float64]
Key = tuple[str, str, str]  # source, provider, term
LAGS = range(8)
MIN_DAYS = 90
MIN_PAIRS = 40


def candidates(gpu: str, window: Window, path: Path = PRICES) -> dict[Key, Series]:
    """Daily median price of every (source, provider, term) whose price changes on >10% of days."""
    raw: dict[Key, dict[dt.date, list[float]]] = defaultdict(lambda: defaultdict(list))
    first, last = window[0].isoformat(), window[1].isoformat()
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if not (row["gpu_model"] or "").startswith(gpu) or not first <= row["observed_date"] <= last:
                continue
            try:
                price = float(row["usd_per_gpu_hour"])
                day = dt.date.fromisoformat(row["observed_date"])
            except (TypeError, ValueError):
                continue
            if 0.05 < price < 100:
                raw[row["source"], row["provider"], row["term"]][day].append(price)
    out = {}
    for key, by_day in raw.items():
        series = {day: float(median(prices)) for day, prices in by_day.items()}
        days = sorted(series)
        changed = sum(series[a] != series[b] for a, b in itertools.pairwise(days))
        if len(days) >= MIN_DAYS and changed / len(days) > 0.10:
            out[key] = series
    return out


def dense(series: Series, window: Window) -> Array:
    """Log price on every calendar day of the window, nan where missing."""
    size = (window[1] - window[0]).days + 1
    out = np.full(size, np.nan)
    for day, value in series.items():
        out[(day - window[0]).days] = np.log(value)
    return out


def correlations(index: Array, price: Array, span: int) -> Array:
    """Correlation of `span`-day log changes at each lag (price leads the index)."""
    a, b = index[span:] - index[:-span], price[span:] - price[:-span]
    out = np.full(len(LAGS), np.nan)
    for k in LAGS:
        left, right = a[k:], b[: b.size - k]
        ok = np.isfinite(left) & np.isfinite(right)
        if ok.sum() >= MIN_PAIRS and left[ok].std() > 0 and right[ok].std() > 0:
            out[k] = np.corrcoef(left[ok], right[ok])[0, 1]
    return out


def largest(index: Array, prices: dict[Key, Array], span: int) -> tuple[float, Key | None, int]:
    best: tuple[float, Key | None, int] = (0.0, None, 0)
    for key, price in prices.items():
        r = correlations(index, price, span)
        if np.isfinite(r).any():
            k = int(np.nanargmax(r))
            if r[k] > best[0]:
                best = (float(r[k]), key, k)
    return best


def shift_test(index: Array, prices: dict[Key, Array], span: int, margin: int = 15) -> tuple[float, float]:
    """(p-value, 95th percentile) of the largest correlation under circular shifts."""
    observed = largest(index, prices, span)[0]
    null = np.array([largest(np.roll(index, s), prices, span)[0]
                     for s in range(margin, index.size - margin)])
    return float((1 + (null >= observed).sum()) / (1 + null.size)), float(np.percentile(null, 95))


def main() -> None:
    for name, gpu in SERIES.items():
        index = dense(published(name, TRAIN), TRAIN)
        prices = {k: dense(v, TRAIN) for k, v in candidates(gpu, TRAIN).items()}
        print(f"\n{name}: {len(prices)} daily-moving candidates")
        for span in (1, 7):
            r, key, lag = largest(index, prices, span)
            p, q = shift_test(index, prices, span)
            print(f"  {span}-day changes: largest correlation {r:+.2f} {key} lag {lag}; "
                  f"95% of shifted {q:.2f}; p={p:.3f}")


if __name__ == "__main__":
    main()
