"""E42: do the three publishers' indexes move together, or does one lead? (development only)

Weekly log changes (Wednesday to Wednesday, so weeks do not overlap) of each published
series are correlated with each other series' change the same week and one or two weeks
earlier. A link would show a shared input or a lag that a replica could use.
"""

import logging
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from cit_replica.ceiling import desk_target
from cit_replica.levels_ornn import target
from cit_replica.patterns import load
from cit_replica.sd_catchup import correlation
from cit_replica.sd_weekday import END, START

LOG = logging.getLogger(__name__)
FAMILIES = ("H100", "B200")
LAGS = (0, 1, 2)
OUTPUT = Path("private/results/cross_index.txt")
WEEK = timedelta(7)


def weekly(values: dict[date, float]) -> dict[date, float]:
    """Log change from the previous Wednesday's value to each Wednesday's value."""
    first = START + timedelta((2 - START.weekday()) % 7)
    out: dict[date, float] = {}
    day = first + WEEK
    while day <= END:
        if day in values and day - WEEK in values:
            out[day] = float(np.log(values[day] / values[day - WEEK]))
        day += WEEK
    return out


def series(gpu: str) -> dict[str, dict[date, float]]:
    long_export = load()
    return {
        "SiliconData": weekly(long_export[f"SD{gpu}RT"]),
        "Ornn": weekly(target(f"ORNN{gpu}")),
        "ComputeDesk": weekly(desk_target(f"DESK{gpu}")),
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines: list[str] = []
    for gpu in FAMILIES:
        found = series(gpu)
        for follower, y in found.items():
            for leader, x in found.items():
                if follower == leader:
                    continue
                cells = []
                for lag in LAGS:
                    pairs = [
                        (x[d - lag * WEEK], y[d]) for d in y if d - lag * WEEK in x
                    ]
                    cells.append(
                        f"lag {lag}w {correlation(pairs):+.2f} (n={len(pairs)})"
                    )
                lines.append(f"{gpu} {follower} after {leader}: " + ", ".join(cells))
    OUTPUT.write_text("\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
