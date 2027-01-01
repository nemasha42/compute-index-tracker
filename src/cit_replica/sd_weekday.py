"""E40: how much of Silicon Data's daily movement sits on one weekday? (development days only)

The publisher says its basis adjustments are recalibrated weekly. If one weekday carries
that step and a replica cannot see it, the replica is flat on that weekday. The script
gives the correlation such a replica would reach with every other day exact, for each
weekday in turn, and whether the change on a weekday is undone over the next four days.
"""

import logging
from datetime import date
from pathlib import Path

import numpy as np

from cit_replica.ceiling import publication_pairs
from cit_replica.patterns import DAYS, load

LOG = logging.getLogger(__name__)
START = date(2025, 12, 15)
END = date(2026, 11, 30)
FOLLOWING = 4
OUTPUT = Path("private/results/sd_weekday.txt")


def steps(values: dict[date, float]) -> tuple[np.ndarray, np.ndarray]:
    """One-day log changes over consecutive publication days, with their weekdays."""
    window = {d: v for d, v in values.items() if START <= d <= END}
    pairs = publication_pairs(window)
    change = np.array([np.log(window[d] / window[p]) for p, d in pairs])
    weekday = np.array([d.weekday() for _, d in pairs])
    return change, weekday


def report(name: str, values: dict[date, float]) -> list[str]:
    change, weekday = steps(values)
    squares = (change - change.mean()) ** 2
    lines = [f"{name}: {len(change)} daily changes"]
    for number in sorted(set(weekday.tolist())):
        here = weekday == number
        blind = np.where(here, 0.0, change)
        ceiling = float(np.corrcoef(blind, change)[0, 1])
        starts = [i for i in np.flatnonzero(here) if i + FOLLOWING < len(change)]
        first = change[starts]
        rest = np.array([change[i + 1 : i + 1 + FOLLOWING].sum() for i in starts])
        reversal = (
            float(np.corrcoef(first, rest)[0, 1]) if len(starts) >= 10 else np.nan
        )
        lines.append(
            f"  {DAYS[number]}: days {int(here.sum())}, share of squared movement "
            f"{squares[here].sum() / squares.sum():.3f}, best correlation if blind "
            f"{ceiling:.3f}, next-{FOLLOWING}-day relation {reversal:+.2f}"
        )
    return lines


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines: list[str] = []
    for name, values in sorted(load().items()):
        if any(tag in name.upper() for tag in ("SDH100", "SDB200", "SDA100")):
            lines.extend(report(name, values))
    OUTPUT.write_text("\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
