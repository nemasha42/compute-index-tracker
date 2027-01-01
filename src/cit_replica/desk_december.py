"""E65: the Compute Desk rules frozen on 2026-12-29, scored on December days.

E23 froze a geometric mix of list-price series per Desk index and E21 one vendor's price
for DESKH100. Both were built on days to 2026-11-30. Nothing is re-chosen here:
the recipe and the scale come from the earlier days, December is only scored.

The earlier loaders stop at their module's LAST date, so this script moves that date.
"""

import logging
from datetime import date

import numpy as np

from cit_replica import asof, ceiling, movers, rules
from cit_replica.ceiling import Daily, publication_pairs
from cit_replica.levels import candidates, mixture
from cit_replica.smoothed import CANDIDATE, smoothed, vendor_figures

LOG = logging.getLogger(__name__)
DEVELOPMENT_END = date(2026, 11, 30)
END = date(2026, 12, 29)
SERIES_GPUS = {"DESKH100": "H100", "DESKH200": "H200", "DESKB200": "B200"}
# The weights first recorded for DESKH100 (private/results/levels.txt), chosen before the
# E45 fix that made each price usable only from the next day.
FIRST_RECORDED = {"skypilot/lambda/on_demand weight 0.3": 0.567,
                  "skypilot/shadeform/on_demand weight 0.3": 0.333,
                  "skypilot/gcp/spot weight 0.3": 0.100}
STEP = 0.3


def development_mix(series: str) -> dict[str, float]:
    """The E23 mix as the current code builds it from days to DEVELOPMENT_END."""
    ceiling.LAST = movers.LAST = rules.LAST = DEVELOPMENT_END
    target = ceiling.desk_target(series)
    published = np.array([target[d] for d in sorted(target)])
    levels = candidates(movers.load(SERIES_GPUS[series], lag=1), target)
    return mixture(levels, published, len(published) // 2)[1]


def mixed_level(series: str, weights: dict[str, float], days: list[date]) -> np.ndarray:
    """Weighted geometric mean of the named smoothed price series on the given days."""
    inputs = movers.load(SERIES_GPUS[series], lag=1)
    total = np.zeros(len(days))
    for label, weight in weights.items():
        name, step = label.rsplit(" weight ", 1)
        values, present = rules.panel_matrix({name: inputs.get(name, {})}, days)
        level = np.where(present[:, 0] > 0, values[:, 0], np.nan)
        total += weight * np.log(smoothed(level, float(step)))
    return np.exp(total)


def score(label: str, level: np.ndarray, target: Daily) -> None:
    """Log level error and change correlation, later development days and December."""
    days = sorted(target)
    published = np.array([target[d] for d in days])
    development = sum(d <= DEVELOPMENT_END for d in days)
    half = development // 2
    ratio = level / published
    scale = float(np.median(ratio[:half][np.isfinite(ratio[:half])]))
    position = {d: i for i, d in enumerate(days)}
    for name, first, stop in (("later development days", half, development),
                              ("December", development, len(days))):
        error = ratio[first:stop] / scale - 1
        seen = np.isfinite(error)
        pairs = [(position[p], position[d]) for p, d in publication_pairs(target)
                 if first <= position[d] < stop]
        x = np.array([np.log(level[d] / level[p]) for p, d in pairs])
        y = np.array([np.log(published[d] / published[p]) for p, d in pairs])
        ok = np.isfinite(x)
        correlation = (float(np.corrcoef(x[ok], y[ok])[0, 1])
                       if np.std(x[ok]) > 1e-12 and np.std(y[ok]) > 1e-12 else float("nan"))
        if not seen.any():
            LOG.info("%s, %s: no day priced of %s", label, name, stop - first)
            continue
        LOG.info("%s, %s: level error %.4f, mean miss %+.4f, largest %.4f, change correlation "
                 "%+.2f, days %s of %s", label, name, float(np.sqrt(np.mean(error[seen] ** 2))),
                 float(np.mean(error[seen])), float(np.max(np.abs(error[seen]))), correlation,
                 int(seen.sum()), stop - first)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    mixes = {series: development_mix(series) for series in SERIES_GPUS}
    ceiling.LAST = movers.LAST = asof.LAST = rules.LAST = END
    for series in SERIES_GPUS:
        target = ceiling.desk_target(series)
        days = sorted(target)
        LOG.info("%s weights: %s", series, mixes[series])
        score(f"{series} E23 mix", mixed_level(series, mixes[series], days), target)
        score(f"{series} constant", np.ones(len(days)), target)
        last = target[max(d for d in days if d <= DEVELOPMENT_END)]
        held = np.array([target[d] / last - 1 for d in days if d > DEVELOPMENT_END])
        LOG.info("%s last November value held, December: level error %.4f", series,
                 float(np.sqrt(np.mean(held ** 2))))
        if series == "DESKH100":
            score("DESKH100 E23 first recorded weights",
                  mixed_level(series, FIRST_RECORDED, days), target)
            figures = vendor_figures(asof.History(), "H100", series, target)
            score("DESKH100 E21 Shadeform", smoothed(figures[CANDIDATE], STEP), target)


if __name__ == "__main__":
    main()
