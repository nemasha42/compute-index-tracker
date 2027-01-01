"""E49: can other providers' prices close the gap the Vast.ai rule leaves against Ornn?

The Vast.ai rule (mean of the 10th, 50th and 90th percentile rented, verified price over
the publication date's own New York day) is added to the provider series of E24, and the
greedy geometric mix is built on the first part of the development days. Provider prices
are used from the day after they were seen. Development days only.
"""

import logging
from datetime import timedelta

import numpy as np

from cit_replica import movers
from cit_replica.levels import SPLITS, candidates, change_correlation, mixture
from cit_replica.levels_ornn import PANELS, target
from cit_replica.smoothed import level_error
from cit_replica.vast_ornn import INDEXES, STATISTICS, window_mean
from cit_replica.vast_refine import load

LOG = logging.getLogger(__name__)
NAME = "vast rented verified"


def vast_level(model: str, days: list) -> np.ndarray:
    parts = [load(model, s)["rented=yes/verified=yes"] for s in STATISTICS]
    price = {h: sum(p[h] for p in parts) / 3
             for h in set(parts[0]) & set(parts[1]) & set(parts[2])}
    return np.array([window_mean(price, d + timedelta(1)) for d in days])


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, gpu in PANELS:
        history = target(name)
        days = sorted(history)
        published = np.array([history[d] for d in days])
        vast = vast_level(INDEXES[name], days)
        for split in (0.5, *SPLITS):
            cut = int(len(days) * split)
            levels = candidates(movers.load(gpu, lag=1), history, split)
            levels[NAME] = vast
            mixed, used = mixture(levels, published, cut)
            LOG.info("%s (%s rows) split %.1f: Vast alone %.4f corr %+.3f; mix %.4f corr %+.3f; %s",
                     name, gpu, split, level_error(vast, published, cut),
                     change_correlation(vast, history, split),
                     level_error(mixed, published, cut),
                     change_correlation(mixed, history, split),
                     " + ".join(f"{share:.3f} x {key}" for key, share in used.items()))


if __name__ == "__main__":
    main()
