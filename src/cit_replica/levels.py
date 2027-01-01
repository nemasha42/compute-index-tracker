"""E23: does any held price series stay in a steady ratio to an index's level?

Every (source, provider, term) daily mean, carried up to 30 days, raw and with the 30/70
step. The series with the least varying ratio to the index on the first half of the
publication days is scored on the second half with one scale fitted on the first, and
compared with a flat line. A weighted geometric mean of a few series, built greedily on
the first half, is scored the same way. Prices are lagged one day. Development dates only.
"""

import logging

import numpy as np

from cit_replica import movers, rules, sd_data
from cit_replica.ceiling import (
    FIRST,
    LAST,
    VALUES,
    Daily,
    desk_target,
    publication_pairs,
)
from cit_replica.smoothed import WEIGHTS, correlation, level_error, smoothed

LOG = logging.getLogger(__name__)
COVERAGE = 0.9
SHARES = np.arange(0.1, 1.0, 0.1)
ADDITIONS = 3
SPLITS = (0.4, 0.6, 0.7)


def candidates(series: dict[str, Daily], target: Daily,
               split: float = 0.5) -> dict[str, np.ndarray]:
    """Carried and smoothed level of every series priced on most of the building days.

    Later days play no part in choosing which series are eligible.
    """
    days = sorted(target)
    cut = int(len(days) * split)
    values, present = rules.panel_matrix(series, days)
    out: dict[str, np.ndarray] = {}
    for column, name in enumerate(series):
        seen = present[:, column] > 0
        if seen[:cut].mean() < COVERAGE:
            continue
        level = np.where(seen, values[:, column], np.nan)
        for weight in WEIGHTS:
            out[f"{name} weight {weight}"] = smoothed(level, weight)
    return out


def steadiest(levels: dict[str, np.ndarray], published: np.ndarray, half: int) -> str:
    """The series whose log ratio to the index varies least on the first half."""
    spread = {name: np.nanstd(np.log(level[:half] / published[:half]))
              for name, level in levels.items()}
    return min(spread, key=spread.get)


def mixture(levels: dict[str, np.ndarray], published: np.ndarray,
            half: int) -> tuple[np.ndarray, dict[str, float]]:
    """Greedy geometric mix whose ratio to the index varies least on the first half."""
    def spread(logs: np.ndarray) -> float:
        return float(np.nanstd(logs[:half] - np.log(published[:half])))

    first = steadiest(levels, published, half)
    used = {first: 1.0}
    mixed = np.log(levels[first])
    for _ in range(ADDITIONS):
        trials = [(spread(t), name, float(share), t) for name, level in levels.items()
                  for share in SHARES for t in [(1 - share) * mixed + share * np.log(level)]]
        value, name, share, trial = min(trials, key=lambda item: item[0])
        if value >= spread(mixed):
            break
        mixed = trial
        used = {k: v * (1 - share) for k, v in used.items()}
        used[name] = used.get(name, 0.0) + share
    return np.exp(mixed), used


def change_correlation(level: np.ndarray, target: Daily, split: float = 0.5) -> float:
    days = sorted(target)
    position = {d: i for i, d in enumerate(days)}
    pairs = publication_pairs(target)
    x = np.array([np.log(level[position[d]] / level[position[p]]) for p, d in pairs])
    y = np.array([np.log(target[d] / target[p]) for p, d in pairs])
    later = int(len(x) * split)
    return correlation(x[later:], y[later:])


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for gpu, targets in movers.FAMILIES.items():
        # A price seen on a day is used from the next day: several sources are read
        # after the publisher's cut-off, and most rows carry no time of day.
        series = movers.load(gpu, lag=1)
        for name in targets:
            target = (desk_target(name) if name.startswith("DESK")
                      else sd_data.published(name, (FIRST, LAST), VALUES))
            published = np.array([target[d] for d in sorted(target)])
            half = len(published) // 2
            levels = candidates(series, target)
            chosen = steadiest(levels, published, half)
            errors = {k: level_error(v, published, half) for k, v in levels.items()}
            best = min(errors, key=lambda k: np.nan_to_num(errors[k], nan=np.inf))
            LOG.info("%s: %s candidates; chosen on first half %s, later error %.3f, later change "
                     "correlation %+.2f; flat line %.3f; best picked in hindsight %s %.3f", name, len(levels), chosen,
                     errors[chosen], change_correlation(levels[chosen], target),
                     level_error(np.ones_like(published), published, half),
                     best, errors[best])
            mixed, used = mixture(levels, published, half)
            LOG.info("%s mix built on first half: later error %.3f, later change correlation %+.2f "
                     "(first half spread %.3f); %s",
                     name, level_error(mixed, published, half), change_correlation(mixed, target),
                     np.nanstd(np.log(mixed[:half] / published[:half])),
                     " + ".join(f"{v:.3f} x {k}" for k, v in used.items()))
            for split in SPLITS:
                cut = int(len(published) * split)
                other, chosen_again = mixture(candidates(series, target, split), published, cut)
                LOG.info("%s mix at split %.1f: later error %.3f, correlation %+.2f, priced %d/%d; %s",
                         name, split, level_error(other, published, cut),
                         change_correlation(other, target, split),
                         int(np.isfinite(other[cut:]).sum()), len(published) - cut,
                         " + ".join(chosen_again))


if __name__ == "__main__":
    main()
