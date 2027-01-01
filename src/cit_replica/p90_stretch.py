"""E74: does Ornn follow the dear level less when it stands far above the middle one?

That is what a trim of extreme prices would look like. Weights are fitted as in E72,
separately for changes starting from a low or a high p90/median ratio. Days already seen.
"""

import logging
from datetime import date

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.level_weights import LEVELS, block_error
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY
from cit_replica.vast_refine import load, window

LOG = logging.getLogger(__name__)
FIRST = date(2025, 12, 15)
LAST = date(2026, 12, 28)


def main() -> None:
    """Log the p90 weight below and above the median p90/median ratio for H100 and B200."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, model in (("ORNNH100", "H100_SXM"), ("ORNNB200", "B200")):
        later = load_target(VALUES / "ornn_public.csv", series, "public")
        history: dict[date, float] = {**later, **target(series)}
        days = sorted(day for day in history if FIRST <= day <= LAST)
        published = np.array([history[day] for day in days])
        parts = np.array([window(load(model, name)[KEY], days, 0, 24) for name in LEVELS])
        moves = (np.diff(parts, axis=1) / published[:-1]).T
        index = np.diff(published) / published[:-1]
        stretch = (parts[2] / parts[1])[:-1]
        valid = np.isfinite(moves).all(axis=1) & np.isfinite(stretch)
        middle = float(np.median(stretch[valid]))
        for label, mask in (("low", stretch <= middle), ("high", stretch > middle)):
            rows = valid & mask
            weights = np.linalg.lstsq(moves[rows], index[rows], rcond=None)[0]
            LOG.info(
                "%s %s stretch (split at %.2f): p90 weight %.2f se %.2f (%d changes)",
                series, label, middle, weights[2], block_error(moves[rows], index[rows]),
                rows.sum(),
            )


if __name__ == "__main__":
    main()
