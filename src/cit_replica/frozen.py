"""E18: a ceiling for memoryless formulas, from days on which no stored panel quote changed.

A fixed rule that reads only the quotes held today (carried as in rules.py, without their
age) and on the previous publication day cannot move when the two are identical. The best change correlation any
such rule can reach is then set by the index's own movement on those days, whatever the
formula. Rules with their own schedule (re-weighting, recalibration, trailing windows
longer than the step) are not bound by it. Development dates only.
"""

import csv
import logging
from collections import defaultdict
from datetime import date

import numpy as np

from cit_replica import rules, sd_data
from cit_replica.ceiling import FIRST, LAST, VALUES, desk_target, publication_pairs

LOG = logging.getLogger(__name__)
FAMILIES = {"H100": ["SDH100RT", "DESKH100"], "A100": ["SDA100RT"],
            "H200": ["DESKH200"], "B200": ["SDB200RT", "DESKB200"]}


def ceiling(y: np.ndarray, moving: np.ndarray) -> float:
    """Highest Pearson correlation with y of any vector that is zero where `moving` is False."""
    centred = y - y.mean()
    frozen = ~moving
    if not frozen.any():
        return 1.0
    if not moving.any():
        return 0.0
    # project centred y on the centred vectors that are constant over the frozen days
    best = centred.copy()
    best[frozen] = centred[frozen].mean()
    return float(np.linalg.norm(best) / np.linalg.norm(centred))


def panel_quotes(gpu: str) -> dict[tuple[str, date], tuple[tuple[str, ...], ...]]:
    """Every stored on-demand quote of each panel provider and day, nothing collapsed."""
    sources = sd_data.PANEL_SOURCE | {"digitalocean": "skypilot"}
    held: dict[tuple[str, date], list[tuple[str, ...]]] = defaultdict(list)
    with sd_data.PRICES.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if not row["gpu_model"].startswith(gpu) or row["term"] != "on_demand":
                continue
            if row["source"] not in sources.get(row["provider"], "").split("+"):
                continue
            try:
                day = date.fromisoformat(row["observed_date"])
            except ValueError:
                LOG.warning("unreadable date in %s row of %s", gpu, row["provider"])
                continue
            held[row["provider"], day].append(tuple(row[name] for name in (
                "gpu_model", "gpu_count", "region", "usd_per_gpu_hour", "available", "source")))
    return {key: tuple(sorted(quotes)) for key, quotes in held.items()}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for gpu, names in FAMILIES.items():
        for wide in (False,):
            codes: dict[tuple[tuple[str, ...], ...], float] = {}
            providers: dict = defaultdict(dict)
            for (provider, day), quotes in panel_quotes(gpu).items():
                providers[provider][day] = codes.setdefault(quotes, len(codes) + 1.0)
            for name in names:
                target = (desk_target(name) if name.startswith("DESK")
                          else sd_data.published(name, (FIRST, LAST), VALUES))
                for lag in (0, 1):
                    days = sorted({d for p in publication_pairs(target) for d in p})
                    values, present = rules.panel_matrix(
                        providers, [d - rules.timedelta(lag) for d in days])
                    at = {d: i for i, d in enumerate(days)}
                    pairs = publication_pairs(target)
                    moving = np.array([
                        bool(np.any(values[at[p]] != values[at[d]])
                             or np.any(present[at[p]] != present[at[d]])) for p, d in pairs])
                    y = np.array([np.log(target[d] / target[p]) for p, d in pairs])
                    weekly = moving | np.array([d.weekday() == 0 for _, d in pairs])
                    share = float(np.sum(y[~moving] ** 2) / np.sum(y**2))
                    LOG.info("%s %s lag %s: %s of %s steps with no input change, holding %.0f%% of "
                             "squared index moves; ceiling %.2f, %.2f if every Monday may move too", name,
                             "panel", lag, int((~moving).sum()), len(pairs),
                             100 * share, ceiling(y, moving), ceiling(y, weekly))


if __name__ == "__main__":
    main()
