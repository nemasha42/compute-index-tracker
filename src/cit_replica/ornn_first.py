"""E51: does the first form of Ornn history follow a window ending at 16:00 New York?

Third-party copies hold an earlier form of the history, stamped 20:00 UTC (16:00 New
York). The prediction, fixed by that stamp before any score was computed, is that the
E27 rule fits it with its 24-hour window ending at 16:00 (8 hours before midnight),
with no fitted number. The midnight window is the comparison.
"""

import csv
import logging
from datetime import date
from pathlib import Path

from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SOURCE = Path("private/raw/gh_copies/ornn_vintages.csv")
VINTAGE = "first_1600NY"
SERIES = {"ORNNH100": "H100_SXM", "ORNNB200": "B200", "ORNNH200": "H200"}
PREDICTED = -8
OUTPUT = Path("private/results/ornn_first.txt")


def published(name: str) -> dict[date, float]:
    with SOURCE.open() as handle:
        return {date.fromisoformat(r["date"]): float(r["value"])
                for r in csv.DictReader(handle)
                if r["series"] == name and r["vintage"] == VINTAGE}


def report(name: str, model: str) -> list[str]:
    history = published(name)
    days = sorted(history)
    levels = {o: mean3(model, KEY, days, o, 24) for o in range(-24, 25)}
    results = {o: scores(levels[o], history) for o in levels}
    best_error = min(results, key=lambda o: results[o][0])
    best_corr = max(results, key=lambda o: results[o][1])
    lines = [f"{name} {days[0]}..{days[-1]} ({len(days)} days)"]
    for label, o in (("16:00 (predicted)", PREDICTED), ("midnight", 0)):
        error, corr, count = results[o]
        lines.append(f"  {label}: days {count} error {error:.4f} corr {corr:.3f}")
    lines.append(f"  seen after scoring: lowest error {results[best_error][0]:.4f} at "
                 f"{best_error:+d}h, highest corr {results[best_corr][1]:.3f} at {best_corr:+d}h")
    for month in sorted({d.strftime("%Y-%m") for d in days}):
        part = {d: v for d, v in history.items() if d.strftime("%Y-%m") == month}
        error, corr, count = scores(mean3(model, KEY, sorted(part), PREDICTED, 24), part)
        lines.append(f"    {month} at 16:00: days {count} error {error:.4f} corr {corr:.3f}")
    return lines


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines: list[str] = []
    for name, model in SERIES.items():
        lines.extend(report(name, model))
    OUTPUT.write_text("\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
