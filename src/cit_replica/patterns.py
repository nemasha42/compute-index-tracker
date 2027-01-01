"""E1: how often and on which weekdays each published series changes."""

import collections
import csv
import datetime as dt
import itertools
from pathlib import Path

VALUES = Path("private/values/literature.csv")
LONG_EXPORT = "compute-futures-basis-risk"
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def load(path: Path = VALUES) -> dict[str, dict[dt.date, float]]:
    """Return the long-export series, keyed by series name."""
    series: dict[str, dict[dt.date, float]] = collections.defaultdict(dict)
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if LONG_EXPORT in row["source_url"]:
                series[row["series"]][dt.date.fromisoformat(row["date"])] = float(row["value"])
    return dict(series)


def weekday_change_share(values: dict[dt.date, float]) -> dict[str, tuple[int, int]]:
    """For each weekday, (days changed from the previous observation, days observed)."""
    counts = {day: [0, 0] for day in DAYS}
    dates = sorted(values)
    for previous, current in itertools.pairwise(dates):
        bucket = counts[DAYS[current.weekday()]]
        bucket[0] += values[current] != values[previous]
        bucket[1] += 1
    return {day: (changed, total) for day, (changed, total) in counts.items()}


def main() -> None:
    for name, values in sorted(load().items()):
        for label, start in (("all", dt.date.min), ("since 2025-12-15", dt.date(2025, 12, 15))):
            window = {d: v for d, v in values.items() if d >= start}
            shares = weekday_change_share(window)
            cells = " ".join(f"{d}={c}/{t}" for d, (c, t) in shares.items() if t)
            print(f"{name} [{label}] {cells}")


if __name__ == "__main__":
    main()
