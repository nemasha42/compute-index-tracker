"""E46: is Ornn's daily value weighted by volume within the day?

Volume is stood in for by the number of rented, verified GPUs in each hour. The hourly
price is the mean of the 10th, 50th and 90th percentiles. The count-weighted daily mean
is compared with the plain mean of the same hours. One scale is fitted on the first half
of the development days; the error is read on the second. Development days only.
"""

import logging
from datetime import UTC, date, datetime, timedelta

import numpy as np

from cit_replica.levels_ornn import target
from cit_replica.smoothed import level_error
from cit_replica.vast_ornn import (
    INDEXES,
    MIN_HOURS,
    NEW_YORK,
    STATISTICS,
    changes_score,
)
from cit_replica.vast_refine import load

LOG = logging.getLogger(__name__)
KEY = "rented=yes/verified=yes"
LAGS = (0, 1)


def day_means(price: dict[int, float], count: dict[int, float],
              day: date) -> tuple[float, float]:
    """Plain and count-weighted mean of the 24 hours ending at 00:00 New York on `day`."""
    end = int(datetime(day.year, day.month, day.day, tzinfo=NEW_YORK).astimezone(UTC)
              .timestamp())
    hours = [s for s in range(end - 24 * 3600, end, 3600) if s in price and s in count]
    values = np.array([price[s] for s in hours])
    weights = np.array([count[s] for s in hours])
    if len(hours) < MIN_HOURS or weights.sum() <= 0:
        return float("nan"), float("nan")
    return float(values.mean()), float((values * weights).sum() / weights.sum())


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, model in INDEXES.items():
        history = target(name)
        days = sorted(history)
        published = np.array([history[d] for d in days])
        half = len(days) // 2
        parts = [load(model, s)[KEY] for s in STATISTICS]
        count = load(model, "count")[KEY]
        price = {s: sum(p[s] for p in parts) / 3
                 for s in set(parts[0]) & set(parts[1]) & set(parts[2])}
        for lag in LAGS:
            means = [day_means(price, count, d + timedelta(lag)) for d in days]
            plain, weighted = (np.array(column) for column in zip(*means, strict=True))
            gap = np.nanmax(np.abs(weighted / plain - 1))
            LOG.info("%s lag %+d: %s days, coverage %.2f, largest weighted/plain gap %.4f",
                     name, lag, len(days), np.isfinite(plain).mean(), gap)
            for label, level in (("plain", plain), ("count-weighted", weighted)):
                LOG.info("  %-15s later error %.4f, correlation first %+.3f later %+.3f",
                         label, level_error(level, published, half),
                         changes_score(level, history, True),
                         changes_score(level, history, False))


if __name__ == "__main__":
    main()
