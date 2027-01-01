"""E43: which price window does each copy of Ornn history follow? (development days only)

The May 2026 copy and the November 2026 copy differ on shared dates. The Vast.ai rule is
run with its 24-hour window moved by one hour at a time and scored against each copy on the
dates both hold. A different best window for each copy would mean the calculation window
moved and the history was recalculated.
"""

import logging
from pathlib import Path

from cit_replica.ceiling import VALUES
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SERIES = {"ORNNH100": "H100_SXM", "ORNNB200": "B200"}
OFFSETS = range(-24, 25)
OUTPUT = Path("private/results/ornn_copies.txt")


def report(name: str, model: str) -> list[str]:
    path = VALUES / "ornn.csv"
    copies = {c: load_target(path, name, c) for c in ("may", "nov")}
    days = sorted(set(copies["may"]) & set(copies["nov"]))
    levels = {o: mean3(model, KEY, days, o, 24) for o in OFFSETS}
    lines = [f"{name}: {len(days)} shared days"]
    for copy, values in copies.items():
        shared = {d: values[d] for d in days}
        results = {o: scores(levels[o], shared) for o in OFFSETS}
        by_error = min(results, key=lambda o: results[o][0])
        by_change = max(results, key=lambda o: results[o][1])
        lines.append(
            f"  {copy} copy: at 0h error {results[0][0]:.4f} corr {results[0][1]:.3f}; "
            f"lowest error {results[by_error][0]:.4f} at {by_error:+d}h; "
            f"highest corr {results[by_change][1]:.3f} at {by_change:+d}h"
        )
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
