"""E28: does the Vast.ai price history follow Silicon Data or Compute Desk?

A candidate is one statistic (10th, median, 90th percentile or their mean) of one GPU
version, rented or all, verified or all hosts, over 24 hours ending before the index is
published (the previous New York day, or up to 14:00 New York on the day), then one of
the memory weights. One scale, fitted on the first half of the days. Candidates are chosen
on the first half and scored on the second. Development days up to 2026-11-30 only.
"""

import json
import logging
from datetime import date

import numpy as np

from cit_replica import sd_data
from cit_replica.ceiling import FIRST, LAST, VALUES, Daily, desk_target
from cit_replica.levels import change_correlation, mixture, steadiest
from cit_replica.smoothed import WEIGHTS, level_error, smoothed
from cit_replica.vast_history import MODELS, STORE
from cit_replica.vast_refine import window

LOG = logging.getLogger(__name__)
TARGETS = {
    "SDH100RT": "H100", "SDA100RT": "A100", "SDB200RT": "B200",
    "DESKH100": "H100", "DESKH200": "H200", "DESKB200": "B200",
}
STATISTICS = ("p10", "median", "p90")
OFFSETS = (-24, -10)
COVERAGE = 0.9


def hourly(model: str) -> dict[str, dict[int, float]]:
    """Every statistic and the mean of the three percentiles, by rented and verified."""
    loaded = {}
    for name in STATISTICS:
        stored = json.loads((STORE / f"{model.replace(' ', '_')}_{name}.json").read_text())
        loaded[name] = {
            k: {int(s): v for s, v in p.items()} for k, p in stored["series"].items()
        }
    out: dict[str, dict[int, float]] = {}
    for rented in ("yes", "any"):
        for verified in ("yes", "any"):
            key = f"rented={rented}/verified={verified}"
            parts = [loaded[name].get(key, {}) for name in STATISTICS]
            for name, part in zip(STATISTICS, parts, strict=True):
                out[f"{model} {name} {key}"] = part
            shared = set(parts[0]) & set(parts[1]) & set(parts[2])
            out[f"{model} mean3 {key}"] = {s: sum(p[s] for p in parts) / 3 for s in shared}
    return out


def candidates(gpu: str, days: list[date]) -> dict[str, np.ndarray]:
    half = len(days) // 2
    out: dict[str, np.ndarray] = {}
    for model in (m for m in MODELS if m.split()[0] == gpu):
        for name, points in hourly(model).items():
            for offset in OFFSETS:
                level = window(points, days, offset, 24)
                seen = np.isfinite(level)
                if min(seen[:half].mean(), seen[half:].mean()) < COVERAGE:
                    continue
                for weight in WEIGHTS:
                    out[f"{name} offset {offset}h weight {weight}"] = smoothed(level, weight)
    return out


def report(label: str, level: np.ndarray, target: Daily, published: np.ndarray) -> None:
    half = len(published) // 2
    LOG.info("  %s: first-half spread %.3f corr %+.2f | later error %.3f corr %+.2f", label,
             np.nanstd(np.log(level[:half] / published[:half])), first_correlation(level, target),
             level_error(level, published, half), change_correlation(level, target))


def first_correlation(level: np.ndarray, target: Daily) -> float:
    """Change correlation on the first half of the days, for choosing."""
    days = sorted(target)
    half = len(days) // 2
    return change_correlation(level[:half], {d: target[d] for d in days[:half]}, 0.0)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, gpu in TARGETS.items():
        target = (desk_target(name) if name.startswith("DESK")
                  else sd_data.published(name, (FIRST, LAST), VALUES))
        days = sorted(target)
        published = np.array([target[d] for d in days])
        levels = candidates(gpu, days)
        LOG.info("%s: %s candidates, %s days %s..%s", name, len(levels), len(days), days[0], days[-1])
        if not levels:
            continue
        flat = level_error(np.ones_like(published), published, len(days) // 2)
        LOG.info("  flat line later error %.3f", flat)
        chosen = steadiest(levels, published, len(days) // 2)
        report(f"by level: {chosen}", levels[chosen], target, published)
        by_change = max(levels, key=lambda k: np.nan_to_num(first_correlation(levels[k], target), nan=-2))
        report(f"by changes: {by_change}", levels[by_change], target, published)
        mixed, used = mixture(levels, published, len(days) // 2)
        report("mix: " + " + ".join(f"{v:.2f} x {k}" for k, v in used.items()), mixed, target, published)


if __name__ == "__main__":
    main()
