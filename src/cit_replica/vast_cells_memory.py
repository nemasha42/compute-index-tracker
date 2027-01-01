"""E90: does Ornn blend the previous day's market price into the E82 cell rule?

Level on day D is (1 - a) times the cell rule on D plus a times the rule on D - 1. The
weight a is chosen on 1 August to 26 November (lowest level error) and scored later.
"""

import logging
from datetime import date, timedelta

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import PERIODS, SERIES, cell_level, published

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_memory.txt"
WEIGHTS = [i / 20 for i in range(13)]


def blended(model: str, days: list[date], weight: float) -> np.ndarray:
    today = cell_level(model, days, "25/50/25")
    before = cell_level(model, [d - timedelta(1) for d in days], "25/50/25")
    return np.where(np.isfinite(before), (1 - weight) * today + weight * before, today)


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
                w: score(dict(zip(days, blended(model, days, w), strict=True)), part)
                for w in WEIGHTS}
        best = min(WEIGHTS, key=lambda w: results[early][w].rmse_pct)
        for label, weight in (("no blend", 0.0), (f"chosen weight {best:.2f}", best)):
            lines.append(f"{name} {label}: " + "; ".join(
                f"{period} {results[period][weight].rmse_pct:.2f}% / "
                f"{results[period][weight].change_correlation:+.2f}" for period in (early, late)))
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
