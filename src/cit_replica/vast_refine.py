"""E26: tighten the E25 figure: window timing, percentile weights and GPU categories.

Every choice is made on the first half of the development days and scored on the second.
The scale is one constant from the first half. The holdout is not read.
"""

import json
import logging
from datetime import UTC, date, datetime, timedelta

import numpy as np

from cit_replica.ceiling import Daily
from cit_replica.levels_ornn import target
from cit_replica.smoothed import level_error
from cit_replica.vast_history import STORE
from cit_replica.vast_ornn import INDEXES, NEW_YORK, STATISTICS, changes_score

LOG = logging.getLogger(__name__)
OFFSETS = range(-12, 37)
LENGTHS = (1, 6, 12, 24, 36, 48)
STEPS = 20


def load(model: str, name: str) -> dict[str, dict[int, float]]:
    stored = json.loads((STORE / f"{model}_{name}.json").read_text())["series"]
    return {k: {int(s): v for s, v in p.items()} for k, p in stored.items()}


def window(points: dict[int, float], days: list[date], offset: int, length: int) -> np.ndarray:
    """Mean of the hours in [end - length, end), end = 00:00 New York on day+1 plus offset."""
    out = []
    for day in days:
        after = day + timedelta(1)
        end = int(datetime(after.year, after.month, after.day, tzinfo=NEW_YORK)
                  .astimezone(UTC).timestamp()) + offset * 3600
        values = [points[s] for s in range(end - length * 3600, end, 3600) if s in points]
        out.append(np.mean(values) if len(values) * 2 >= length else np.nan)
    return np.array(out)


def blend(parts: list[np.ndarray], published: np.ndarray,
          half: int) -> tuple[tuple[float, ...], np.ndarray]:
    """Non-negative weights summing to 1 with the steadiest first-half ratio."""
    best = None
    for i in range(STEPS + 1):
        for j in range(STEPS + 1 - i):
            weights = (i / STEPS, j / STEPS, (STEPS - i - j) / STEPS)
            level = sum(w * p for w, p in zip(weights, parts, strict=True))
            spread = np.nanstd(np.log(level[:half] / published[:half]))
            if best is None or spread < best[0]:
                best = (spread, weights, level)
    return best[1], best[2]


def score(label: str, level: np.ndarray, history: Daily) -> tuple[float, float]:
    """Log both halves; return (first-half spread, later error)."""
    published = np.array([history[d] for d in sorted(history)])
    half = len(published) // 2
    spread = float(np.nanstd(np.log(level[:half] / published[:half])))
    error = level_error(level, published, half)
    LOG.info("  %-58s first spread %.4f corr %+.3f | later error %.4f corr %+.3f | coverage %.2f",
             label, spread, changes_score(level, history, True), error,
             changes_score(level, history, False), np.isfinite(level).mean())
    return spread, error


def mean3(model: str, key: str, days: list[date], offset: int, length: int) -> np.ndarray:
    parts = [window(load(model, name)[key], days, offset, length) for name in STATISTICS]
    return sum(parts) / 3


def categories(model: str, days: list[date], history: Daily, offset: int, length: int) -> None:
    stats = {name: load(model, f"v2_{name}") for name in (*STATISTICS, "count")}
    cells: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for key in stats["median"]:
        if "rented=yes" not in key or any(key not in stats[n] for n in stats):
            continue
        level = sum(window(stats[n][key], days, offset, length) for n in STATISTICS) / 3
        count = window(stats["count"][key], days, offset, length)
        if np.isfinite(level).mean() >= 0.9:
            cells[key] = (level, count)
    groups = {"all": lambda k: True, "datacenter": lambda k: "datacenter=yes" in k,
              "private": lambda k: "datacenter=no" in k, "8+": lambda k: "range=8+" in k,
              "4-7": lambda k: "range=4-7" in k, "1-3": lambda k: "range=1-3" in k}
    for verified in ("verified=yes", "verified="):
        for label, keep in groups.items():
            chosen = [v for k, v in cells.items() if keep(k) and verified in k]
            if not chosen:
                continue
            levels = np.array([c[0] for c in chosen])
            counts = np.where(np.isfinite(levels), np.nan_to_num(np.array([c[1] for c in chosen])), 0)
            total = counts.sum(axis=0)
            mixed = np.where(total > 0, (np.nan_to_num(levels) * counts).sum(axis=0)
                             / np.where(total > 0, total, 1), np.nan)
            score(f"count-weighted {label} {verified or 'any'}", mixed, history)
    for key, (level, _) in cells.items():
        score(key, level, history)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    key = "rented=yes/verified=yes"
    for name, model in INDEXES.items():
        history = target(name)
        days = sorted(history)
        published = np.array([history[d] for d in days])
        half = len(days) // 2
        LOG.info("%s", name)
        stored = {n: load(model, n)[key] for n in STATISTICS}
        trials = []
        for length in LENGTHS:
            for offset in OFFSETS:
                level = sum(window(stored[n], days, offset, length) for n in STATISTICS) / 3
                spread = np.nanstd(np.log(level[:half] / published[:half]))
                trials.append((float(spread), offset, length, level))
        spread, offset, length, level = min(trials, key=lambda t: t[0])
        score(f"timing: offset {offset:+d}h length {length}h", level, history)
        score("base: offset +0h length 24h", mean3(model, key, days, 0, 24), history)
        parts = [window(stored[n], days, offset, length) for n in STATISTICS]
        weights, blended = blend(parts, published, half)
        score("weights p10/median/p90 " + "/".join(f"{w:.2f}" for w in weights), blended, history)
        for label, part in zip(STATISTICS, parts, strict=True):
            score(f"{label} alone", part, history)
        categories(model, days, history, offset, length)
        months = sorted({(d.year, d.month) for d in days})
        ratio = published / blended
        LOG.info("  monthly ratio published/blend: %s", " ".join(
            f"{y}-{m:02d}:{np.nanmedian(ratio[[i for i, d in enumerate(days) if (d.year, d.month) == (y, m)]]):.3f}"
            for y, m in months))


if __name__ == "__main__":
    main()
