"""Copy diagnostics on common calendar dates."""

from datetime import timedelta
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from scipy.stats import binomtest

from .ornn_data import Series, load_target

Array = NDArray[np.float64]
DAY = timedelta(days=1)


def blocks(n: int) -> NDArray[np.int64]:
    starts = np.random.default_rng(42).integers(n, size=(2000, (n + 6) // 7, 1))
    return ((starts + np.arange(7)) % n).reshape(2000, -1)[:, :n]


def weights(old: Series, new: Series) -> Array:
    days = sorted(
        d for d in old.keys() & new.keys() if d - DAY in old and d + DAY in old
    )
    x = np.array([[old[d - DAY] - old[d], old[d + DAY] - old[d]] for d in days])
    y = np.array([new[d] - old[d] for d in days])

    def solve(a: Array, b: Array) -> Array:
        return np.linalg.lstsq(a, b, rcond=None)[0]

    w = solve(x, y)
    low, high = np.percentile(
        [solve(x[i], y[i]) for i in blocks(len(y))], [2.5, 97.5], axis=0
    )
    mask = y != 0
    hits = np.sum(y * x[:, 1] > 0)
    print(
        "previous,next",
        w,
        "CI",
        low,
        high,
        "sign",
        hits,
        mask.sum(),
        binomtest(int(hits), int(mask.sum())).pvalue,
    )
    return w


def windows(hourly: Array, shift: int) -> Array:
    n = (len(hourly) - 24) // 24
    return hourly[shift : shift + n * 24].reshape(n, 24).mean(axis=1)


def estimate(old: Array, new: Array) -> int:
    x = np.diff(old)
    weight = x @ (new[:-1] - old[:-1]) / (x @ x)
    walk = np.cumsum(np.random.default_rng(7).normal(size=240024))
    base = windows(walk, 0)
    delta = np.diff(base)
    grid = [
        delta @ (windows(walk, h)[:-1] - base[:-1]) / (delta @ delta) for h in range(24)
    ]
    return int(np.argmin(np.abs(np.array(grid) - weight)))


if __name__ == "__main__":
    path = Path("private/values/ornn.csv")
    for gpu in ("A100", "H100", "B200"):
        old, new = [load_target(path, "ORNN" + gpu, c) for c in ("may", "nov")]
        days = sorted(old.keys() & new.keys())
        print(
            gpu,
            len(days),
            np.sqrt(np.mean([(new[d] / old[d] - 1) ** 2 for d in days])) * 100,
        )
        if gpu != "A100":
            weights(old, new)
            mean = np.mean(
                [v for d, v in new.items() if "2025-09-24" <= str(d) < "2026-09-01"]
            )
            viewed = [d for d in new if "2026-09-01" <= str(d) <= "2026-11-26"]
            print(
                len(viewed),
                np.sqrt(
                    np.mean(
                        [
                            [(new[d - DAY] / new[d] - 1) ** 2, (mean / new[d] - 1) ** 2]
                            for d in viewed
                        ],
                        axis=0,
                    )
                )
                * 100,
            )
