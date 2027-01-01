"""E70: is the H100 miss in daily moves late in 2026 a few bad days or spread out?

Diagnostic on days already seen. The rule is E27 (mean of the three Vast.ai levels).
"""

import logging
from datetime import date

import numpy as np

from cit_replica.b200_signal import SPANS
from cit_replica.ceiling import VALUES
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
WORST = 3


def main() -> None:
    """Log the share of squared move-miss carried by the worst days, per window."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    later = load_target(VALUES / "ornn_public.csv", "ORNNH100", "public")
    history: dict[date, float] = {**later, **target("ORNNH100")}
    for label, first, last in SPANS:
        days = sorted(day for day in history if first <= day <= last)
        published = np.array([history[day] for day in days])
        replica = mean3("H100_SXM", KEY, days, 0, 24)
        miss = np.diff(np.log(replica)) - np.diff(np.log(published))
        squared = np.where(np.isfinite(miss), miss**2, 0.0)
        order = np.argsort(squared)[::-1][:WORST]
        named = ", ".join(f"{days[i + 1]} {100 * miss[i]:+.1f}%" for i in order)
        LOG.info(
            "%s: worst %d of %d days carry %.0f%% of the squared miss (%s)",
            label, WORST, len(squared), 100 * squared[order].sum() / squared.sum(), named,
        )


if __name__ == "__main__":
    main()
