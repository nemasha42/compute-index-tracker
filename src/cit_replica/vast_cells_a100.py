"""E83: does the frozen E82 cell rule also fit Ornn A100, a series it was never tried on?

Nothing is chosen here: the rule and its level mixes are those of vast_cells. The primary
test, fixed before scoring, is the 25/50/25 mix on A100 SXM4 (the card E34 used). PCIe cards
alone and both pooled are reported beside it.
"""

import datetime as dt
import logging

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import KEY, PERIODS, cell_level, published, weighted
from cit_replica.vast_refine import load, mean3, window

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_a100.txt"
CARDS = ("A100_SXM4", "A100_PCIE")


def pooled(days: list[dt.date], mix: str) -> np.ndarray:
    """Both cards, each card's cell level weighted by its rented, verified GPUs."""
    levels, counts = [], []
    for card in CARDS:
        levels.append(cell_level(card, days, mix))
        cells = load(card, "v2_count")
        counts.append(np.nansum([window(points, days, 0, 24) for key, points in cells.items()
                                 if "rented=yes" in key and "verified=yes" in key], axis=0))
    return weighted(np.array(levels), np.array(counts))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    history = published("ORNNA100")
    lines = []
    for period, (first, last) in PERIODS.items():
        days = sorted(d for d in history if first <= d <= last)
        if not days:
            lines.append(f"ORNNA100 {period}: no published values yet")
            continue
        part = {d: history[d] for d in days}
        rules = {"SXM4, no cells, plain": mean3(CARDS[0], KEY, days, 0, 24),
                 "SXM4, cells, plain": cell_level(CARDS[0], days, "plain"),
                 "SXM4, cells, 25/50/25 (primary)": cell_level(CARDS[0], days, "25/50/25"),
                 "PCIe, cells, 25/50/25": cell_level(CARDS[1], days, "25/50/25"),
                 "both cards, cells, 25/50/25": pooled(days, "25/50/25")}
        for rule, values in rules.items():
            result = score(dict(zip(days, values, strict=True)), part)
            lines.append(f"ORNNA100 {period} {rule}: {result.rmse_pct:.2f}% / "
                         f"{result.change_correlation:+.2f} ({result.days}d)")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
