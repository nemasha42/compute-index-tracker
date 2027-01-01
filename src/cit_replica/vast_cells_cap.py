"""E93: does a cap on one cell's share of the weight improve the E82 cell rule?

Both published index rules that disclose a cap limit one provider's weight. Here no cell may
carry more than a given share of the rented GPUs; the excess is spread over the other cells
in proportion. The cap is chosen on 1 August to 26 November and scored on later days.
"""

import logging
from datetime import date

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import PERIODS, SERIES, published, weighted
from cit_replica.vast_cells_weights import cells

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_cap.txt"
CAPS = (0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0)


def capped(counts: np.ndarray, cap: float) -> np.ndarray:
    """Weights summing to 1 over the cells, none above the cap (equal if the cap is too low)."""
    present = counts > 0
    number = int(present.sum())
    if number == 0:
        return np.zeros_like(counts)
    if cap * number <= 1:
        return present / number
    weights = counts / counts.sum()
    fixed = np.zeros(len(counts), dtype=bool)
    while (over := (weights > cap + 1e-12) & ~fixed).any():
        fixed |= over
        free = present & ~fixed
        weights = np.where(fixed, cap, 0.0)
        weights[free] = (1 - cap * fixed.sum()) * counts[free] / counts[free].sum()
    return weights


def level(model: str, days: list[date], cap: float) -> np.ndarray:
    held = cells(model, days)
    levels = np.array([v[0] for v in held.values()])
    counts = np.array([v[1] for v in held.values()])
    usable = np.where(np.isfinite(levels), counts, 0.0)
    shares = np.array([capped(usable[:, i], cap) for i in range(len(days))]).T
    return weighted(levels, shares)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    early, late = list(PERIODS)[:2]
    lines = []
    for name, model in SERIES.items():
        history = published(name)
        results = {}
        for period in (early, late):
            first, last = PERIODS[period]
            days = sorted(d for d in history if first <= d <= last)
            part = {d: history[d] for d in days}
            results[period] = {
                c: score(dict(zip(days, level(model, days, c), strict=True)), part)
                for c in CAPS}
        best = min(CAPS, key=lambda c: results[early][c].rmse_pct)
        for label, cap in (("no cap", 1.0), (f"chosen cap {best:.2f}", best)):
            lines.append(f"{name} {label}: " + "; ".join(
                f"{period} {results[period][cap].rmse_pct:.2f}% / "
                f"{results[period][cap].change_correlation:+.2f}" for period in (early, late)))
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
