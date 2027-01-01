"""E69: is B200's low daily-change correlation late in 2026 more noise or less signal?

Diagnostic on days already seen. The rule is E27 (mean of the three Vast.ai levels).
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
SPANS = (
    ("2025-12-15 to 2026-07-31", date(2025, 12, 15), date(2026, 7, 31)),
    ("2026-08-01 to 11-26", date(2026, 8, 1), date(2026, 11, 26)),
    ("2026-11-27 to 12-28", date(2026, 11, 27), date(2026, 12, 28)),
)


def main() -> None:
    """Log the spread of published changes, of the replica's error in changes, and both fits."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, model in (("ORNNB200", "B200"), ("ORNNH100", "H100_SXM")):
        later = load_target(VALUES / "ornn_public.csv", series, "public")
        history = {**later, **target(series)}
        for label, first, last in SPANS:
            days = sorted(day for day in history if first <= day <= last)
            published = np.array([history[day] for day in days])
            replica = mean3(model, KEY, days, 0, 24)
            valid = np.isfinite(replica)
            moved = np.diff(np.log(published[valid]))
            copied = np.diff(np.log(replica[valid]))
            LOG.info(
                "%s %s: index moves %.2f%%, replica miss in moves %.2f%%, corr %.2f, days %d",
                series, label, 100 * moved.std(), 100 * (copied - moved).std(),
                np.corrcoef(copied, moved)[0, 1], valid.sum(),
            )


if __name__ == "__main__":
    main()
