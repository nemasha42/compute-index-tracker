"""E21: a single vendor's list price, smoothed with Compute Desk's published 30/70 step.

The daily figure is the mean of one SkyPilot vendor's on-demand prices as they stood at
16:30 New York. The candidate index is that figure (weight 1) or P = 0.3 M + 0.7 P before
it (weight 0.3), stepped over publication days. The Shadeform H100 candidate was found by
the review of E20 after E19 had pointed at Shadeform, so it is also re-selected among all
vendors on the first half of the days and scored on the second. Development dates only.
"""

import logging

import numpy as np

from cit_replica import asof, rules, sd_data
from cit_replica.ceiling import (
    FIRST,
    LAST,
    VALUES,
    Daily,
    desk_target,
    publication_pairs,
)

LOG = logging.getLogger(__name__)
WEIGHTS = (0.3, 1.0)
CANDIDATE = "skypilot/shadeform"
MIN_STEPS = 30


def smoothed(figure: np.ndarray, weight: float) -> np.ndarray:
    """P = weight * figure + (1 - weight) * P before, restarting after an unpriced day."""
    out = figure.copy()
    for i in range(1, len(out)):
        if np.isfinite(out[i]) and np.isfinite(out[i - 1]):
            out[i] = out[i - 1] + weight * (figure[i] - out[i - 1])
    return out


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    seen = np.isfinite(a) & np.isfinite(b)
    if seen.sum() < MIN_STEPS or np.std(a[seen]) < 1e-12 or np.std(b[seen]) < 1e-12:
        return float("nan")
    return float(np.corrcoef(a[seen], b[seen])[0, 1])


def level_error(level: np.ndarray, published: np.ndarray, half: int) -> float:
    """RMSE of replica/published - 1 on the later days, one scale fitted on the earlier."""
    ratio = level / published
    early, late = ratio[:half][np.isfinite(ratio[:half])], ratio[half:][np.isfinite(ratio[half:])]
    if len(early) < MIN_STEPS or len(late) < MIN_STEPS:
        return float("nan")
    return float(np.sqrt(np.mean((late / np.median(early) - 1) ** 2)))


def vendor_figures(history: asof.History, gpu: str, name: str,
                   target: Daily) -> dict[str, np.ndarray]:
    """Carried daily mean of every SkyPilot vendor on the index's publication days."""
    cutoff = asof.CUTOFFS["16:30 NY"]
    rows = [r for r in asof.rebuilt(history, gpu, True, cutoff)
            if r.provider.startswith("skypilot/")]
    providers = rules.figures(rows, "mean")
    values, present = rules.panel_matrix(providers, sorted(target))
    LOG.debug("%s: %s vendors", name, len(providers))
    return {vendor: np.where(present[:, i] > 0, values[:, i], np.nan)
            for i, vendor in enumerate(providers)}


def share_as_high(scores: list[float], value: float) -> float:
    """Part of the defined shifted scores at least as high as the real one."""
    defined = np.array([s for s in scores if np.isfinite(s)])
    if not np.isfinite(value) or not len(defined):
        return float("nan")
    return float(np.mean(defined >= value))


def evaluate(name: str, target: Daily, figures: dict[str, np.ndarray]) -> None:
    days = sorted(target)
    position = {d: i for i, d in enumerate(days)}
    pairs = publication_pairs(target)
    before = np.array([position[p] for p, _ in pairs])
    after = np.array([position[d] for _, d in pairs])
    published = np.array([target[d] for d in days])
    y = np.log(published[after]) - np.log(published[before])
    half = len(y) // 2
    levels = {(vendor, w): smoothed(figure, w)
              for vendor, figure in figures.items() for w in WEIGHTS}
    keys = list(levels)
    steps = [np.log(levels[k][after]) - np.log(levels[k][before]) for k in keys]
    early = [i for i, s in enumerate(steps) if np.isfinite(s[:half]).sum() >= MIN_STEPS
             and np.count_nonzero(np.abs(np.nan_to_num(s[:half])) > 1e-9) >= 8]

    def pick(changes: np.ndarray) -> tuple[int, float]:
        scores = np.nan_to_num([correlation(steps[i][:half], changes[:half]) for i in early],
                               nan=-1.0)
        chosen = early[int(np.argmax(scores))]
        return chosen, correlation(steps[chosen][half:], changes[half:])

    shifts = range(30, len(y) - 30)  # every shift at least 30 steps from the truth
    if (CANDIDATE, 0.3) in levels:
        x = steps[keys.index((CANDIDATE, 0.3))]
        value = correlation(x, y)
        share = share_as_high([correlation(x, np.roll(y, s)) for s in shifts], value)
        LOG.info("%s Shadeform 30/70: %+.3f over %s changes (first half %+.3f, second %+.3f), "
                 "share of shifts as high %.3f, later level error %.3f", name, value,
                 np.isfinite(x).sum(), correlation(x[:half], y[:half]),
                 correlation(x[half:], y[half:]), share,
                 level_error(levels[CANDIDATE, 0.3], published, len(days) // 2))
    chosen, later = pick(y)
    share = share_as_high([pick(np.roll(y, s))[1] for s in shifts], later)
    LOG.info("%s chosen on first half among %s vendor-weights: %s weight %s scores %+.3f on "
             "second (share of shifts as high %.3f), later level error %.3f", name, len(early),
             keys[chosen][0], keys[chosen][1], later, share,
             level_error(levels[keys[chosen]], published, len(days) // 2))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    history = asof.History()
    for gpu, names in asof.FAMILIES.items():
        for name in names:
            target = (desk_target(name) if name.startswith("DESK")
                      else sd_data.published(name, (FIRST, LAST), VALUES))
            evaluate(name, target, vendor_figures(history, gpu, name, target))


if __name__ == "__main__":
    main()
