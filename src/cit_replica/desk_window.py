"""E48: does Compute Desk's blend move with a trailing average of market prices?

The methodology has a trade leg averaging the trailing 14 days. The blend before
smoothing is recovered from the published value P as C = (P - 0.7 * P_prev) / 0.3. Its
daily change is correlated with the daily change of the trailing W-day average of the
rented, verified Vast.ai price, using only days before the publication date. Development
days to 2026-11-30 only.
"""

import logging
from datetime import date, timedelta

import numpy as np

from cit_replica.ceiling import desk_target, publication_pairs
from cit_replica.vast_ornn import STATISTICS, window_mean
from cit_replica.vast_refine import load

LOG = logging.getLogger(__name__)
MODELS = {"DESKH100": "H100_SXM", "DESKH200": "H200", "DESKB200": "B200"}
WINDOWS = (1, 3, 7, 10, 14, 21, 28)
LAST = date(2026, 11, 30)
HALF_CENT = 0.005


def trailing(price: dict[int, float], day: date, width: int) -> float:
    """Mean of the daily means of the `width` calendar days before `day`."""
    values = [window_mean(price, day - timedelta(k)) for k in range(width)]
    known = [v for v in values if np.isfinite(v)]
    return float(np.mean(known)) if len(known) * 2 >= width else float("nan")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, model in MODELS.items():
        published = {d: v + HALF_CENT for d, v in desk_target(series).items() if d <= LAST}
        blend = {day: (published[day] - 0.7 * published[prev]) / 0.3
                 for prev, day in publication_pairs(published)}
        parts = [load(model, s)["rented=yes/verified=yes"] for s in STATISTICS]
        price = {h: sum(p[h] for p in parts) / 3
                 for h in set(parts[0]) & set(parts[1]) & set(parts[2])}
        pairs = publication_pairs(blend)
        y = np.array([np.log(blend[d] / blend[p]) for p, d in pairs])
        LOG.info("%s: %s changes, %s to %s", series, len(pairs), min(blend), max(blend))
        for width in WINDOWS:
            level = {d: trailing(price, d, width) for pair in pairs for d in pair}
            x = np.array([np.log(level[d] / level[p]) for p, d in pairs])
            ok = np.isfinite(x) & np.isfinite(y)
            half = int(ok.sum()) // 2
            a, b = x[ok], y[ok]
            LOG.info("  window %2s days: correlation %+.3f (first half %+.3f, second %+.3f),"
                     " n %s, chance limit %.3f", width, np.corrcoef(a, b)[0, 1],
                     np.corrcoef(a[:half], b[:half])[0, 1],
                     np.corrcoef(a[half:], b[half:])[0, 1], ok.sum(), 2 / np.sqrt(ok.sum()))


if __name__ == "__main__":
    main()
