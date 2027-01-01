"""E44: does the cut-off of today's Ornn history change over time? (development days only)

The Vast.ai rule is run with its 24-hour window moved by one hour at a time and scored
against the current history, one calendar quarter at a time.
"""

import logging
from pathlib import Path

from cit_replica.levels_ornn import target
from cit_replica.ornn_copies import OFFSETS, SERIES
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
OUTPUT = Path("private/results/ornn_quarters.txt")
MINIMUM = 30


def report(name: str, model: str) -> list[str]:
    published = target(name)
    days = sorted(published)
    quarters = sorted({(d.year, (d.month - 1) // 3 + 1) for d in days})
    lines = [name]
    for year, quarter in quarters:
        part = [d for d in days if (d.year, (d.month - 1) // 3 + 1) == (year, quarter)]
        values = {d: published[d] for d in part}
        results = {o: scores(mean3(model, KEY, part, o, 24), values) for o in OFFSETS}
        usable = {o: r for o, r in results.items() if r[2] >= MINIMUM and r[1] == r[1]}
        if not usable:
            continue
        best = max(usable, key=lambda o: usable[o][1])
        lines.append(
            f"  {year}Q{quarter}: {usable[best][2]} days, corr at 0h "
            f"{results[0][1]:.3f}, best {usable[best][1]:.3f} at {best:+d}h, "
            f"error at 0h {results[0][0]:.4f}"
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
