"""E20: does a formula with memory follow the daily changes?

Two forms on the equal-weighted provider mean of list prices: an exponential trailing
average, and a pull of the index toward the current mean (the change is proportional to
the gap between today's mean and yesterday's published value). The gap form is given the
published previous value, which a replica would not have, so it is generous.
Development dates only.
"""

import logging

import numpy as np

from cit_replica import rules, sd_data
from cit_replica.ceiling import FIRST, LAST, VALUES, desk_target, publication_pairs

LOG = logging.getLogger(__name__)
FAMILIES = {"H100": ["SDH100RT", "DESKH100"], "A100": ["SDA100RT"],
            "H200": ["DESKH200"], "B200": ["SDB200RT", "DESKB200"]}
SPEEDS = (0.02, 0.05, 0.1, 0.2, 0.5, 1.0)


def smooth(level: np.ndarray, speed: float) -> np.ndarray:
    out = level.copy()
    for i in range(1, len(out)):
        out[i] = out[i - 1] + speed * (level[i] - out[i - 1])
    return out


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for gpu, targets in FAMILIES.items():
        for wide in (False, True):
            providers = rules.figures(list(rules.records(gpu, wide)), "mean")
            for name in targets:
                target = (desk_target(name) if name.startswith("DESK")
                          else sd_data.published(name, (FIRST, LAST), VALUES))
                pairs = publication_pairs(target)
                days = sorted({d for p in pairs for d in p})
                values, present = rules.panel_matrix(providers, days)
                count = present.sum(axis=1)
                level = values.sum(axis=1) / np.maximum(count, 1)
                at = {d: i for i, d in enumerate(days)}
                usable = [(p, d) for p, d in pairs
                          if min(count[at[p]], count[at[d]]) >= rules.MIN_PROVIDERS]
                before = np.array([at[p] for p, _ in usable])
                after = np.array([at[d] for _, d in usable])
                y = np.array([np.log(target[d] / target[p]) for p, d in usable])
                filled = np.where(count > 0, level, 1.0)
                trailing = {s: np.log(smooth(filled, s)) for s in SPEEDS}
                by_speed = {s: np.corrcoef(t[after] - t[before], y)[0, 1]
                            for s, t in trailing.items()}
                best = max(by_speed, key=by_speed.get)
                previous = np.log([target[p] for p, _ in usable])
                gap = np.log(filled[after]) - previous
                LOG.info("%s %s: %s changes, trailing average best %+.2f (speed %s), pull toward "
                         "current mean %+.2f", name, "wide" if wide else "panel", len(y),
                         by_speed[best], best, np.corrcoef(gap, y)[0, 1])


if __name__ == "__main__":
    main()
