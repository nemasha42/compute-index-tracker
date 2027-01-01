"""E22: do the indexes follow which offers are listed, not only what they cost?

For every SkyPilot vendor and term, four daily figures of the offers listed at 16:30 New
York: mean price, lowest price, number of offers, and mean of each listed offer's first
seen price (moves only when offers appear or vanish). The figure, its direction and the
smoothing weight are chosen on the first half of the publication days and scored on the
second, and the whole choice is repeated on every shifted series of index changes. Also:
which Shadeform H100 offers the DESKH100 link depends on. Development dates only.
"""

import logging
from collections.abc import Callable

import numpy as np

from cit_replica import asof, sd_data
from cit_replica.ceiling import (
    FIRST,
    LAST,
    VALUES,
    Daily,
    desk_target,
    publication_pairs,
)
from cit_replica.smoothed import WEIGHTS, correlation, share_as_high, smoothed

LOG = logging.getLogger(__name__)
Offer = tuple[str, int, str]
Day = dict[Offer, float]
MIN_EARLY_MOVES = 8


def first_seen(listed: list[Day]) -> list[Day]:
    """Each day's offers, each at the price it had when first seen."""
    prices: Day = {}
    for day in listed:
        for offer, price in day.items():
            prices.setdefault(offer, price)
    return [{offer: prices[offer] for offer in day} for day in listed]


def figures(listed: list[Day]) -> dict[str, np.ndarray]:
    def each(days: list[Day], function: Callable[[list[float]], float]) -> np.ndarray:
        return np.array([function(list(d.values())) if d else np.nan for d in days])

    return {"mean": each(listed, np.mean), "lowest": each(listed, min),
            "count": each(listed, len), "availability": each(first_seen(listed), np.mean)}


def listings(history: asof.History, gpu: str, target: Daily) -> dict[tuple[str, str], list[Day]]:
    """Offers of every (vendor, term) on each publication day."""
    cutoff = asof.CUTOFFS["16:30 NY"]
    days = sorted(target)
    out: dict[tuple[str, str], list[Day]] = {}
    for i, day in enumerate(days):
        for row in history.rows(day, cutoff):
            if row.gpu_model.startswith(gpu) and 0.05 < row.usd_per_gpu_hour < 100:
                listed = out.setdefault((row.provider, row.term), [{} for _ in days])
                listed[i][row.gpu_model, row.gpu_count, row.region] = row.usd_per_gpu_hour
    return out


def steps(figure: np.ndarray, weight: float, before: np.ndarray, after: np.ndarray) -> np.ndarray:
    level = np.log(smoothed(figure, weight))
    return level[after] - level[before]


def step_index(target: Daily) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    days = sorted(target)
    position = {d: i for i, d in enumerate(days)}
    pairs = publication_pairs(target)
    before = np.array([position[p] for p, _ in pairs])
    after = np.array([position[d] for _, d in pairs])
    published = np.log([target[d] for d in days])
    return before, after, published[after] - published[before]


def select(columns: np.ndarray, y: np.ndarray) -> tuple[int, float]:
    """(column, second-half score): column and direction chosen on the first half."""
    half = len(y) // 2
    early = np.nan_to_num([correlation(columns[:half, i], y[:half])
                           for i in range(columns.shape[1])])
    chosen = int(np.argmax(np.abs(early)))
    later = correlation(columns[half:, chosen], y[half:])
    return chosen, float(np.sign(early[chosen])) * later


def search(name: str, target: Daily, listed: dict[tuple[str, str], list[Day]]) -> None:
    before, after, y = step_index(target)
    half = len(y) // 2
    names, columns = [], []
    for (vendor, term), days in listed.items():
        for kind, figure in figures(days).items():
            for weight in WEIGHTS:
                x = steps(figure, weight, before, after)
                raw = steps(figure, 1.0, before, after)[:half]
                if np.count_nonzero(np.abs(np.nan_to_num(raw)) > 1e-9) >= MIN_EARLY_MOVES:
                    names.append(f"{vendor}/{term} {kind} weight {weight}")
                    columns.append(x)
    matrix = np.array(columns).T
    chosen, later = select(matrix, y)
    shifted = [select(matrix, np.roll(y, s))[1] for s in range(30, len(y) - 30)]
    LOG.info("%s: %s candidates, chosen %s, second half %+.3f (share of shifts as high %.3f)",
             name, len(names), names[chosen], later, share_as_high(shifted, later))


def without(name: str, target: Daily, listed: list[Day]) -> None:
    """Correlation of the smoothed mean when one offer, region or size is taken out."""
    before, after, y = step_index(target)

    def score(keep: Callable[[Offer], bool]) -> float:
        kept = [{k: v for k, v in day.items() if keep(k)} for day in listed]
        return correlation(steps(figures(kept)["mean"], 0.3, before, after), y)

    offers = sorted({k for day in listed for k in day})
    LOG.info("%s: all %s offers %+.3f", name, len(offers), score(lambda k: True))
    for label, groups in (("offer", offers), ("region", sorted({k[2] for k in offers})),
                          ("size", sorted({k[1] for k in offers}))):
        field = {"region": 2, "size": 1}.get(label)
        left = {g: score(lambda k, g=g, f=field: (k if f is None else k[f]) != g) for g in groups}
        worst = sorted(left, key=lambda g: np.nan_to_num(left[g], nan=1.0))[:4]
        for g in worst:
            days = sum(any((k if field is None else k[field]) == g for k in d) for d in listed)
            LOG.info("  without %s %s (listed %s of %s days): %+.3f", label, g, days,
                     len(listed), left[g])


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    history = asof.History()
    for gpu, names in asof.FAMILIES.items():
        for name in names:
            target = (desk_target(name) if name.startswith("DESK")
                      else sd_data.published(name, (FIRST, LAST), VALUES))
            listed = listings(history, gpu, target)
            search(name, target, listed)
            if name == "DESKH100":
                without(name, target, listed["shadeform", "on_demand"])


if __name__ == "__main__":
    main()
