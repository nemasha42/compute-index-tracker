"""End-exclusive trade windows, labelled by opening local date."""

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
from numpy.typing import ArrayLike

Trade = tuple[datetime, float, int]


def winsorised_mean(prices: ArrayLike, gpus: ArrayLike, alpha: float) -> float:
    p, w = np.asarray(prices, float), np.asarray(gpus, float)
    if (
        p.ndim != 1
        or p.shape != w.shape
        or not 0 <= alpha < 0.5
        or np.any(w <= 0)
        or not w.size
        or not np.isfinite(p + w).all()
    ):
        raise ValueError("invalid sample")
    return float(np.average(clip_pool(p, w, alpha), weights=w))


def clip_pool(p: np.ndarray, w: np.ndarray, alpha: float) -> np.ndarray:
    i = p.argsort()
    cumulative = w[i].cumsum()
    c = cumulative / cumulative[-1]
    lo, hi = p[i[np.searchsorted(c, [alpha, 1 - alpha])]]
    return p.clip(lo, hi)


def hourly_index(trades: Iterable[Trade], alpha: float) -> dict[datetime, float]:
    groups: dict[datetime, list[tuple[float, int]]] = defaultdict(list)
    for t, p, n in trades:
        close = t.astimezone(UTC).replace(
            minute=0, second=0, microsecond=0
        ) + timedelta(hours=1)
        groups[close].append((p, n))
    return {
        t: round(winsorised_mean([p for p, n in rows], [n for p, n in rows], alpha), 3)
        for t, rows in groups.items()
    }


def bucket(t: datetime, cut_hour: int, tz: str) -> date:
    return (t.astimezone(ZoneInfo(tz)) - timedelta(hours=cut_hour)).date()


def daily_pooled(
    trades: Iterable[Trade], alpha: float, cut_hour: int, tz: str = "America/New_York"
) -> dict[date, float]:
    groups: dict[date, list[tuple[float, int]]] = defaultdict(list)
    for t, p, n in trades:
        groups[bucket(t, cut_hour, tz)].append((p, n))
    return {
        d: winsorised_mean([p for p, n in rows], [n for p, n in rows], alpha)
        for d, rows in groups.items()
    }


def daily_mean_of_hourly(
    hourly: Mapping[datetime, float], cut_hour: int, tz: str = "America/New_York"
) -> dict[date, float]:
    values: dict[date, list[float]] = defaultdict(list)
    for close, p in hourly.items():
        values[
            bucket(close.astimezone(UTC) - timedelta(microseconds=1), cut_hour, tz)
        ].append(p)
    zone = ZoneInfo(tz)
    if not values:
        return {}
    first, last = min(values), max(values)
    for offset in range((last - first).days + 1):
        d = first + timedelta(days=offset)
        opening = datetime.combine(d, datetime.min.time(), zone) + timedelta(
            hours=cut_hour
        )
        duration = (opening + timedelta(days=1)).astimezone(UTC) - opening.astimezone(
            UTC
        )
        expected = {
            opening.astimezone(UTC) + timedelta(hours=h)
            for h in range(1, int(duration.total_seconds() // 3600) + 1)
        }
        if len(values[d]) != len(expected) or not expected.issubset(hourly):
            raise ValueError(f"missing hours on {d}")
    return {d: float(np.mean(v)) for d, v in values.items()}


def formula(
    venues: Sequence[Sequence[Trade]], weights: Sequence[float], alpha: float
) -> float:
    if not venues or len(weights) != len(venues) or any(not rows for rows in venues):
        raise ValueError("invalid venues")
    prices = np.array([p for rows in venues for _, p, _ in rows])
    counts = np.array([n for rows in venues for _, _, n in rows])
    # Clip all trades at common GPU-weighted quantiles before venue aggregation.
    if (
        not 0 <= alpha < 0.5
        or np.any(counts <= 0)
        or not np.isfinite(prices + counts).all()
    ):
        raise ValueError("invalid trades")
    clipped = clip_pool(prices, counts, alpha)
    cuts = np.cumsum([len(rows) for rows in venues])
    means = [
        np.average(clipped[a:b], weights=counts[a:b])
        for a, b in zip([0, *cuts[:-1]], cuts)
    ]
    return float(np.dot(weights, means))
