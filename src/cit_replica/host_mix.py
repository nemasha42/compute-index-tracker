"""E77: does mixing another Vast.ai host group into the rented verified price explain the drift?

level = (1 - w) * rented verified + w * other group, each the plain mean of p10, median and
p90. The share w is chosen on August and September and scored on later, already seen days.
"""

import logging
from datetime import date

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SERIES = (("ORNNH100", "H100_SXM"), ("ORNNB200", "B200"))
GROUPS = (
    "rented=yes/verified=no",
    "rented=yes/verified=any",
    "rented=no/verified=yes",
    "rented=any/verified=yes",
)
WINDOWS = (
    ("Aug-Sep", date(2026, 8, 1), date(2026, 9, 30)),
    ("Oct-26 Nov", date(2026, 10, 1), date(2026, 11, 26)),
    ("27 Nov-28 Dec", date(2026, 11, 27), date(2026, 12, 28)),
)
SHARES = tuple(i / 20 for i in range(21))


def measure(level: np.ndarray, published: np.ndarray) -> tuple[float, float]:
    """Root mean square of level/published - 1 and the daily-change correlation."""
    ratio = level / published - 1
    moves, index = (np.diff(x) / x[:-1] for x in (level, published))
    valid = np.isfinite(moves) & np.isfinite(index)
    return (float(np.sqrt(np.nanmean(ratio**2))),
            float(np.corrcoef(moves[valid], index[valid])[0, 1]))


def main() -> None:
    """Log the chosen share of each group and its error on the three windows."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, model in SERIES:
        later = load_target(VALUES / "ornn_public.csv", series, "public")
        history: dict[date, float] = {**later, **target(series)}
        days = sorted(history)
        published = np.array([history[d] for d in days])
        base = mean3(model, KEY, days, 0, 24)
        masks = [np.array([a <= d <= b for d in days]) for _, a, b in WINDOWS]
        for group in GROUPS:
            other = mean3(model, group, days, 0, 24)
            share = min(SHARES, key=lambda w: measure(
                ((1 - w) * base + w * other)[masks[0]], published[masks[0]])[0])
            level = (1 - share) * base + share * other
            alone = np.where(np.isfinite(level), base, np.nan)
            parts = []
            for (name, _, _), mask in zip(WINDOWS, masks, strict=True):
                error, corr = measure(level[mask], published[mask])
                was, was_corr = measure(alone[mask], published[mask])
                parts.append(f"{name} {100 * error:.2f}% / {corr:.3f}, verified alone"
                             f" {100 * was:.2f}% / {was_corr:.3f}"
                             f" ({np.isfinite(level[mask]).sum()}d)")
            LOG.info("%s %-26s w %.2f | %s", series, group, share, " | ".join(parts))


if __name__ == "__main__":
    main()
