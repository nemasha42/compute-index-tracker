"""E41: does a Monday move in Silicon Data catch up with the week before? (development only)

If the weekly recalibration pulls the index towards the market, the Monday step should
follow the change in market prices over the seven days ending the day before. Signals:
rented Vast.ai prices (the Ornn replica) and the series' own change over that week.
The same figure is given for every other weekday as the control.
"""

import logging
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from cit_replica.patterns import DAYS, load
from cit_replica.sd_weekday import END, START
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
MODELS = {"SDH100RT": "H100_SXM", "SDB200RT": "B200", "SDA100RT": "A100_SXM4"}
OUTPUT = Path("private/results/sd_catchup.txt")


def correlation(pairs: list[tuple[float, float]]) -> float:
    kept = np.array([p for p in pairs if np.isfinite(p).all()])
    if len(kept) < 15 or np.ptp(kept[:, 0]) == 0 or np.ptp(kept[:, 1]) == 0:
        return float("nan")
    return float(np.corrcoef(kept[:, 0], kept[:, 1])[0, 1])


def report(name: str, values: dict[date, float]) -> list[str]:
    days = [START + timedelta(i) for i in range((END - START).days + 1)]
    market = dict(zip(days, mean3(MODELS[name], KEY, days, 0, 24), strict=True))
    lines = [f"{name}"]
    for label, series in (("rented Vast.ai", market), ("own series", values)):
        by_weekday: dict[int, list[tuple[float, float]]] = {}
        for day in days:
            before, week = day - timedelta(1), day - timedelta(8)
            if day not in values or before not in values:
                continue
            if before not in series or week not in series:
                continue
            step = float(np.log(values[day] / values[before]))
            signal = float(np.log(series[before] / series[week]))
            by_weekday.setdefault(day.weekday(), []).append((signal, step))
        monday = by_weekday[0]
        half = len(monday) // 2
        others = [correlation(p) for d, p in by_weekday.items() if d != 0]
        lines.append(
            f"  {label}: Monday {correlation(monday):+.2f} ({len(monday)} Mondays; "
            f"first half {correlation(monday[:half]):+.2f}, "
            f"later {correlation(monday[half:]):+.2f}); other weekdays "
            + " ".join(
                f"{DAYS[d]} {c:+.2f}"
                for d, c in zip((d for d in by_weekday if d != 0), others, strict=True)
            )
        )
    return lines


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines: list[str] = []
    for name, values in sorted(load().items()):
        if name in MODELS:
            lines.extend(report(name, values))
    OUTPUT.write_text("\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
