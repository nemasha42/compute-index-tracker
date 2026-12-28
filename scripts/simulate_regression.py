"""Simulate the implemented regression (cit.regression.fit) on artificial prices.

Seeded and deterministic: the same arguments give the same output. The numbers quoted in
ARCHITECTURE.md come from `python scripts/simulate_regression.py --trials 200`.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

import numpy as np
from numpy.typing import NDArray

from cit.regression import fit

WEIGHTS = np.array([0.5, 0.3, 0.2])
TYPES = ["neocloud", "hyperscaler", "other"]
type Matrix = NDArray[np.float64]
type World = Callable[[np.random.Generator, int], tuple[Matrix, Matrix]]


@dataclass(frozen=True)
class Outcome:
    refused: float
    weak: float
    usable: float
    error_median: float | None
    error_p90: float | None
    no_split: float


def prices(rng: np.random.Generator, n: int, move: float) -> Matrix:
    """Three list prices that each change on a given share of dates, by about 5%."""
    jumps = (rng.random((n, 3)) < move) * rng.normal(0, 0.05, (n, 3))
    level: Matrix = rng.uniform(2, 4, 3) * np.exp(np.cumsum(jumps, axis=0))
    return level


def linked(move: float, noise: float) -> World:
    def world(rng: np.random.Generator, n: int) -> tuple[Matrix, Matrix]:
        x = prices(rng, n, move)
        return x, x @ WEIGHTS + rng.normal(0, noise, n)

    return world


def unrelated_walk(rng: np.random.Generator, n: int) -> tuple[Matrix, Matrix]:
    return prices(rng, n, 0.3), 3 + rng.normal(0, 0.03, n).cumsum()


def mean_reverting(rng: np.random.Generator, n: int) -> tuple[Matrix, Matrix]:
    return prices(rng, n, 0.3), 3 + rng.normal(0, 0.05, n)


def duplicate(rng: np.random.Generator, n: int) -> tuple[Matrix, Matrix]:
    x = prices(rng, n, 0.3)
    x[:, 1] = x[:, 0]
    return x, x @ WEIGHTS + rng.normal(0, 0.01, n)


def correlated(rng: np.random.Generator, n: int) -> tuple[Matrix, Matrix]:
    x = prices(rng, n, 0.3)
    x[:, 1] = x[:, 0] * (1 + rng.normal(0, 0.01, n))
    return x, x @ WEIGHTS + rng.normal(0, 0.01, n)


def run(world: World, n: int, trials: int, seed: int) -> Outcome:
    days = [date(2027, 1, 1) + timedelta(days=i) for i in range(n)]
    rng = np.random.default_rng(seed)
    statuses: list[str] = []
    errors: list[float] = []
    no_split = 0
    for _ in range(trials):
        x, y = world(rng, n)
        result: dict[str, Any] = fit(x, y, list("abc"), TYPES, days)
        statuses.append(result["status"])
        if not result["models"]:
            continue
        head = result["models"][0]
        if head["weights_reliability"] != "reliable" or head["combined"]:
            no_split += 1
        truth = dict(zip(TYPES, WEIGHTS, strict=True))
        if head["status"] == "usable" and {w["name"] for w in head["weights"]} == truth.keys():
            errors.append(max(abs(w["weight"] - truth[w["name"]]) for w in head["weights"]))
    fitted = sum(s in ("usable", "weak") for s in statuses)
    return Outcome(
        (trials - fitted) / trials,
        statuses.count("weak") / trials,
        statuses.count("usable") / trials,
        float(np.median(errors)) if errors else None,
        float(np.percentile(errors, 90)) if errors else None,
        no_split / fitted if fitted else 0.0,
    )


def cases() -> list[tuple[str, World, int]]:
    result = [
        (f"linked, moves {move:.0%}, noise {noise:g}", linked(move, noise), n)
        for move in (0.05, 0.1, 0.3)
        for noise in (0.01, 0.05)
        for n in (20, 30, 52, 104)
    ]
    for name, world in (
        ("unrelated random walk", unrelated_walk),
        ("unrelated mean-reverting index", mean_reverting),
        ("two identical providers", duplicate),
        ("two nearly identical providers", correlated),
    ):
        result.extend((name, world, n) for n in (30, 104))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=200)
    args = parser.parse_args(argv)
    if args.trials < 1:
        parser.error("--trials must be at least 1")
    print(
        "| Case | Dates | No fit | Weak | Usable | Weight error if usable (median / 90th) "
        "| Split not reliable, of fits |"
    )
    print("|---|---:|---:|---:|---:|---|---:|")
    for seed, (name, world, n) in enumerate(cases()):
        out = run(world, n, args.trials, 20261228 + seed)
        error = (
            "—"
            if out.error_median is None or out.error_p90 is None
            else f"{out.error_median:.3f} / {out.error_p90:.3f}"
        )
        print(
            f"| {name} | {n} | {out.refused:.0%} | {out.weak:.0%} | {out.usable:.0%} "
            f"| {error} | {out.no_split:.0%} |"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
