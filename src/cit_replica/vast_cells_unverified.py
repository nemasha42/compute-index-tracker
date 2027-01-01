"""E91: do unverified rented hosts belong in the E82 cell rule?

The unverified rented cells are added with their rented-GPU counts scaled by a factor,
0 (the frozen rule) to 1. The factor is chosen on 1 August to 26 November and scored later.
"""

import logging
from datetime import date

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import MIXES, PERIODS, SERIES, published, weighted
from cit_replica.vast_ornn import STATISTICS
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_unverified.txt"
FACTORS = [i / 10 for i in range(11)]


def level(model: str, days: list[date], factor: float) -> np.ndarray:
    stats = {n: load(model, f"v2_{n}") for n in (*STATISTICS, "count")}
    levels, counts = [], []
    for key in stats["median"]:
        if "rented=yes" not in key or not all(key in s for s in stats.values()):
            continue
        scale = 1.0 if key.endswith("verified=yes") else factor
        levels.append(MIXES["25/50/25"](
            [window(stats[n][key], days, 0, 24) for n in STATISTICS]))
        counts.append(scale * window(stats["count"][key], days, 0, 24))
    return weighted(np.array(levels), np.array(counts))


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
                f: score(dict(zip(days, level(model, days, f), strict=True)), part)
                for f in FACTORS}
        best = min(FACTORS, key=lambda f: results[early][f].rmse_pct)
        for label, factor in (("verified only", 0.0), (f"chosen factor {best:.1f}", best)):
            lines.append(f"{name} {label}: " + "; ".join(
                f"{period} {results[period][factor].rmse_pct:.2f}% / "
                f"{results[period][factor].change_correlation:+.2f}" for period in (early, late)))
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
