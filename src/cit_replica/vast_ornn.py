"""E25: do Vast.ai rented-price statistics (500.farm hourly history) reproduce Ornn?

A candidate is one statistic (10th, median, 90th percentile or their mean) of rented or
all GPUs, verified or all hosts, averaged over the 24 hours ending at midnight New York
time of the publication date, or one day earlier or later. Each gets one scale, fitted on
the first half of the days. The candidate is chosen on the first half (by level spread,
and separately by change correlation) and scored on the second. Development days only.
"""

import json
import logging
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np

from cit_replica.ceiling import Daily, publication_pairs
from cit_replica.levels import steadiest
from cit_replica.levels_ornn import target
from cit_replica.smoothed import correlation, level_error
from cit_replica.vast_history import STORE

LOG = logging.getLogger(__name__)
INDEXES = {"ORNNH100": "H100_SXM", "ORNNB200": "B200"}
NEW_YORK = ZoneInfo("America/New_York")
LAGS = (-1, 0, 1)
MIN_HOURS = 12
STATISTICS = ("p10", "median", "p90")


def window_mean(points: dict[int, float], day: date) -> float:
    """Mean of the hourly samples in the 24 hours ending at 00:00 New York on `day`."""
    end = int(datetime(day.year, day.month, day.day, tzinfo=NEW_YORK).astimezone(UTC)
              .timestamp())
    values = [points[s] for s in range(end - 24 * 3600, end, 3600) if s in points]
    return float(np.mean(values)) if len(values) >= MIN_HOURS else float("nan")


def hourly(model: str) -> dict[str, dict[int, float]]:
    """Hourly price series by name, including the mean of the three percentiles."""
    out: dict[str, dict[int, float]] = {}
    loaded = {}
    for name in STATISTICS:
        stored = json.loads((STORE / f"{model}_{name}.json").read_text())["series"]
        loaded[name] = {k: {int(s): v for s, v in p.items()} for k, p in stored.items()}
    for rented in ("yes", "any"):
        for verified in ("yes", "any"):
            key = f"rented={rented}/verified={verified}"
            parts = [loaded[name].get(key, {}) for name in STATISTICS]
            for name, part in zip(STATISTICS, parts, strict=True):
                out[f"{name} {key}"] = part
            shared = set(parts[0]) & set(parts[1]) & set(parts[2])
            out[f"mean3 {key}"] = {s: sum(p[s] for p in parts) / 3 for s in shared}
    return out


def candidates(model: str, days: list[date]) -> dict[str, np.ndarray]:
    out: dict[str, np.ndarray] = {}
    for name, points in hourly(model).items():
        for lag in LAGS:
            level = np.array([window_mean(points, d + timedelta(lag)) for d in days])
            if np.isfinite(level).mean() >= 0.9:
                out[f"{name} lag {lag:+d}"] = level
    return out


def changes_score(level: np.ndarray, history: Daily, first: bool, split: float = 0.5) -> float:
    days = sorted(history)
    at = {d: i for i, d in enumerate(days)}
    pairs = publication_pairs(history)
    cut = int(len(pairs) * split)
    part = pairs[:cut] if first else pairs[cut:]
    x = np.array([np.log(level[at[d]] / level[at[p]]) for p, d in part])
    y = np.array([np.log(history[d] / history[p]) for p, d in part])
    return correlation(x, y)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, model in INDEXES.items():
        history = target(name)
        days = sorted(history)
        published = np.array([history[d] for d in days])
        half = len(days) // 2
        levels = candidates(model, days)
        by_level = steadiest(levels, published, half)
        by_change = max(levels, key=lambda k: np.nan_to_num(
            changes_score(levels[k], history, True), nan=-2.0))
        LOG.info("%s: %s days, %s candidates, flat line %.3f", name, len(days), len(levels),
                 level_error(np.ones_like(published), published, half))
        for how, key in (("level spread", by_level), ("change correlation", by_change)):
            LOG.info("  chosen by first-half %s: %s; later error %.3f, later correlation %+.2f "
                     "(first half %+.2f)", how, key, level_error(levels[key], published, half),
                     changes_score(levels[key], history, False),
                     changes_score(levels[key], history, True))
        hindsight = max(levels, key=lambda k: np.nan_to_num(
            changes_score(levels[k], history, False), nan=-2.0))
        LOG.info("  best later correlation in hindsight: %s %+.2f", hindsight,
                 changes_score(levels[hindsight], history, False))


if __name__ == "__main__":
    main()
