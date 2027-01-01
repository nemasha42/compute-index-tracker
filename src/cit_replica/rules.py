"""Index rules built from price levels, and the best each could do against the published series.

A rule is: one figure per provider and day from its on-demand list prices (mean, median or
lowest), carried up to 30 days, averaged over the providers present with weights of at most
20%. The weights are chosen with the published values in view (an oracle), so the figure is
in-sample and optimistic: a family that stays far below the target here cannot reach it.
Each family is first asked to recover an index planted with random weights of its own kind.
Development dates only (to 2026-11-30).
"""

import csv
import logging
from collections import defaultdict
from collections.abc import Iterable
from datetime import date, timedelta

import numpy as np
from scipy.optimize import minimize

from cit_replica import sd_data
from cit_replica.ceiling import (
    FIRST,
    LAST,
    VALUES,
    Daily,
    desk_target,
    publication_pairs,
)

LOG = logging.getLogger(__name__)
CARRY = 30
CAP = 0.2
MIN_PROVIDERS = 5
STARTS = 24
FIGURES = {"mean": np.mean, "median": np.median, "lowest": np.min}


def records(gpu: str, wide: bool) -> Iterable[sd_data.Record]:
    """Panel: one source per neocloud. Wide: every source and provider as its own member."""
    window = (FIRST - timedelta(CARRY), LAST)
    if not wide:
        # prices.csv spells DigitalOcean in full; PANEL_SOURCE says "do" (kept for the frozen model)
        sources = sd_data.PANEL_SOURCE | {"digitalocean": "skypilot"}
        yield from sd_data.panel_records(gpu, window, sd_data.PRICES, sources)
        return
    skipped = 0
    with sd_data.PRICES.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if not row["gpu_model"].startswith(gpu) or row["term"] != "on_demand":
                continue
            try:
                day = date.fromisoformat(row["observed_date"])
                price = float(row["usd_per_gpu_hour"])
            except ValueError:
                skipped += 1
                continue
            if window[0] <= day <= window[1] and 0.05 < price < 100:
                yield sd_data.Record(day, f"{row['source']}/{row['provider']}", row["gpu_model"], price)
    if skipped:
        LOG.warning("%s wide: %s unreadable rows", gpu, skipped)


def figures(rows: list[sd_data.Record], kind: str) -> dict[str, Daily]:
    groups: dict[tuple[str, date], list[float]] = defaultdict(list)
    for row in rows:
        groups[row.provider, row.day].append(row.price)
    out: dict[str, Daily] = defaultdict(dict)
    for (provider, day), prices in groups.items():
        out[provider][day] = float(FIGURES[kind](prices))
    return dict(out)


def panel_matrix(providers: dict[str, Daily], days: list[date]) -> tuple[np.ndarray, np.ndarray]:
    """(price or 0, present or 0) per day and provider, carrying a price up to CARRY days."""
    values = np.zeros((len(days), len(providers)))
    present = np.zeros_like(values)
    for column, series in enumerate(providers.values()):
        for row, day in enumerate(days):
            for age in range(CARRY + 1):
                price = series.get(day - timedelta(age))
                if price is not None:
                    values[row, column], present[row, column] = price, 1.0
                    break
    return values, present


def index(weights: np.ndarray, values: np.ndarray, present: np.ndarray) -> np.ndarray:
    return values @ weights / (present @ weights)


def step_changes(level: np.ndarray, steps: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    return np.log(level[steps[1]]) - np.log(level[steps[0]])


def loss(theta: np.ndarray, values: np.ndarray, present: np.ndarray,
         steps: tuple[np.ndarray, np.ndarray], y: np.ndarray) -> tuple[float, np.ndarray]:
    """1 minus the change correlation, plus a penalty above the cap, with its gradient."""
    weights = np.exp(theta - theta.max()) + 1e-9  # floor: no day may have zero total weight
    weights /= weights.sum()
    top = values @ weights
    bottom = present @ weights
    model = step_changes(top / bottom, steps)
    centred, target = model - model.mean(), y - y.mean()
    size, target_size = np.linalg.norm(centred), np.linalg.norm(target)
    over = np.maximum(weights - max(CAP, 1 / len(weights)), 0)
    if size < 1e-12:
        r, by_model = 0.0, -target
    else:
        r = float(centred @ target / (size * target_size))
        by_model = -(target / (size * target_size) - r * centred / size**2)
    by_level = np.zeros(len(top))
    np.add.at(by_level, steps[1], by_model)
    np.add.at(by_level, steps[0], -by_model)
    by_weight = (by_level / top) @ values - (by_level / bottom) @ present + 200 * over
    by_theta = weights * (by_weight - by_weight @ weights)
    return 1 - r + 100 * float(over @ over), by_theta


def best_weights(values: np.ndarray, present: np.ndarray, steps: tuple[np.ndarray, np.ndarray],
                 y: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    count = values.shape[1]
    starts = [np.zeros(count)] + [rng.normal(0, 2, count) for _ in range(STARTS - 1)]
    results = [minimize(loss, s, args=(values, present, steps, y), jac=True, method="L-BFGS-B",
                        options={"maxiter": 500}) for s in starts]
    theta = min(results, key=lambda result: result.fun).x
    weights = np.exp(theta - theta.max())
    return weights / weights.sum()


def correlation(weights: np.ndarray, values: np.ndarray, present: np.ndarray,
                steps: tuple[np.ndarray, np.ndarray], y: np.ndarray) -> float:
    model = step_changes(index(weights, values, present), steps)
    return float(np.corrcoef(model, y)[0, 1]) if model.std() > 1e-12 else 0.0


def planted_weights(count: int, rng: np.random.Generator) -> np.ndarray:
    cap = max(CAP, 1 / count)
    weights = rng.dirichlet(np.ones(count))
    for _ in range(100):
        weights = np.minimum(weights, cap)
        weights /= weights.sum()
    return weights


def evaluate(name: str, target: Daily, providers: dict[str, Daily], label: str, lag: int) -> None:
    days = sorted({d for p in publication_pairs(target) for d in p})
    values, present = panel_matrix(providers, [d - timedelta(lag) for d in days])
    usable = present.sum(axis=1) >= MIN_PROVIDERS
    position = {d: i for i, d in enumerate(days)}
    pairs = [(position[p], position[d]) for p, d in publication_pairs(target)
             if usable[position[p]] and usable[position[d]]]
    if len(pairs) < 30:
        LOG.info("%s %s lag %s: only %s usable changes, skipped", name, label, lag, len(pairs))
        return
    kept = np.flatnonzero(present.any(axis=0))
    values, present = values[:, kept], present[:, kept]
    values[~usable], present[~usable] = 1.0, 1.0  # placeholders: no scored step touches them
    steps = (np.array([a for a, _ in pairs]), np.array([b for _, b in pairs]))
    truth = np.array([target.get(d, 1.0) for d in days])
    y = step_changes(truth, steps)
    rng = np.random.default_rng(0)
    planted = step_changes(index(planted_weights(len(kept), rng), values, present), steps)
    recovered = correlation(best_weights(values, present, steps, planted, rng), values, present,
                            steps, planted) if planted.std() > 1e-12 else 0.0
    weights = best_weights(values, present, steps, y, rng)
    model = index(weights, values, present)
    scored = np.unique(np.concatenate(steps))
    offset = np.mean(truth[scored] - model[scored])
    rmse = np.sqrt(np.mean(((model[scored] + offset) / truth[scored] - 1) ** 2))
    plain = np.array([days[b].weekday() != 0 for _, b in pairs])
    rest = (steps[0][plain], steps[1][plain])
    LOG.info(
        "%s %-12s lag %s: %s providers, %s changes, planted recovered %.2f, best %+.2f "
        "(without Mondays %+.2f), tracking error then %.2f%%",
        name, label, lag, len(kept), len(pairs), recovered,
        correlation(weights, values, present, steps, y),
        correlation(best_weights(values, present, rest, y[plain], rng), values, present, rest, y[plain]),
        100 * rmse,
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    targets = {
        "H100": ["SDH100RT", "DESKH100"], "A100": ["SDA100RT"],
        "H200": ["DESKH200"], "B200": ["SDB200RT", "DESKB200"],
    }
    for gpu, names in targets.items():
        for wide in (False, True):
            rows = list(records(gpu, wide))
            for kind in FIGURES:
                providers = figures(rows, kind)
                for name in names:
                    target = (desk_target(name) if name.startswith("DESK")
                              else sd_data.published(name, (FIRST, LAST), VALUES))
                    for lag in (0, 1):
                        evaluate(name, target, providers, f"{'wide' if wide else 'panel'} {kind}", lag)


if __name__ == "__main__":
    main()
