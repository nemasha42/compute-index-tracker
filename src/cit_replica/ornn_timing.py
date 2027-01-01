"""E45: which hours can a value stamped D use, and does yesterday's value beat the replica?

Scores the frozen Ornn rule on the days of E27 under three windows, the baseline that
repeats the previous published value, and the correlation without its largest changes.
"""

import logging
from datetime import timedelta

import numpy as np

from cit_replica.ceiling import VALUES, publication_pairs
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import INDEXES, KEY, ORNN_LAST, scores
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
# Offsets in hours. A sample stamped t averages the hour before t, so offset 0 covers
# 23:00 of the day before to 23:00, offset 1 the exact New York day.
WINDOWS = {"as scored in E27": 0, "exact New York day": 1, "day before only": -24}
LARGEST = 3


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    first = ORNN_LAST + timedelta(1)
    for name, model in INDEXES.items():
        every = load_target(VALUES / "ornn_public.csv", name, "public")
        unseen = {d: v for d, v in every.items() if d >= first}
        days = sorted(unseen)
        for label, offset in WINDOWS.items():
            error, corr, count = scores(mean3(model, KEY, days, offset, 24), unseen)
            LOG.info("%s %s: error %.4f corr %+.3f days %s", name, label, error, corr, count)
        repeat = np.array([every.get(d - timedelta(1), np.nan) / unseen[d] - 1 for d in days])
        LOG.info("%s yesterday's value: error %.4f", name, np.sqrt(np.nanmean(repeat ** 2)))
        level = dict(zip(days, mean3(model, KEY, days, 0, 24)))
        pairs = publication_pairs(unseen)
        x = np.array([np.log(level[d] / level[p]) for p, d in pairs])
        y = np.array([np.log(unseen[d] / unseen[p]) for p, d in pairs])
        keep = np.argsort(np.abs((x - x.mean()) * (y - y.mean())))[:-LARGEST]
        LOG.info("%s without %s largest changes: corr %+.3f; daily spread replica %.4f "
                 "published %.4f", name, LARGEST, np.corrcoef(x[keep], y[keep])[0, 1],
                 x.std(), y.std())


if __name__ == "__main__":
    main()
