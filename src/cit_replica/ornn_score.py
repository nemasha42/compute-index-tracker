"""Calendar-aligned diagnostics."""

import itertools
from datetime import date
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from .ornn_data import Series
from .ornn_vintage import DAY, Array, blocks

START = date(2025, 9, 24)
VALID = date(2026, 6, 1)
VIEW = date(2026, 9, 1)
FRESH = date(2026, 11, 27)


def calendar(a: date, b: date) -> list[date]:
    return [a + i * DAY for i in range((b - a).days)]


def error(r: Array, p: Array) -> float:
    return float(np.sqrt(np.mean((r / p - 1) ** 2)))


def corr(x: Array, y: Array) -> float:
    if len(x) < 2 or not np.ptp(x) or not np.ptp(y):
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def changes(days: list[date], values: Array) -> Array:
    return np.diff(np.log(values), axis=0)[
        np.array([b - a == DAY for a, b in itertools.pairwise(days)], dtype=bool)
    ]


def report(
    part: str,
    days: list[date],
    target: Series,
    pred: Array,
    level: float,
    record: str = "",
    registry: Path = Path("private/derived/ornn/registry.jsonl"),
) -> None:
    fresh = {d for d in days if d >= FRESH}
    if fresh:
        usable = {
            d
            for d, value in zip(days, pred)
            if d in fresh and d in target and d - DAY in target and np.isfinite(value)
        }
        if len(usable) < 60:
            raise ValueError("need 60 fresh observations")
        if not record or record not in registry.read_text().splitlines():
            raise ValueError("unregistered")
    p = np.array([target[d] for d in days])
    carry = np.array([target[d - DAY] for d in days])
    base = error(carry, p)
    y = changes(days, p)
    for label, r in [
        ("replica", pred),
        ("carry baseline, not a replica", carry),
        ("constant baseline, not a replica", np.full(len(days), level)),
    ]:
        residual = r / p - 1
        x = changes(days, r)
        rho = corr(x, y)
        extra = "undefined"
        if np.isfinite(rho):
            i = blocks(len(x))
            a = x[i] - x[i].mean(axis=1, keepdims=True)
            b = y[i] - y[i].mean(axis=1, keepdims=True)
            with np.errstate(invalid="ignore"):
                ci = np.nanpercentile(
                    (a * b).sum(1) / np.sqrt((a * a).sum(1) * (b * b).sum(1)),
                    [2.5, 97.5],
                )
            keep = np.argsort(abs(x * y))[:-3]
            extra = f"{rho:.3f} CI {ci} Spearman {corr(rankdata(x), rankdata(y)):.3f} trimmed {corr(x[keep], y[keep]):.3f}"
        e = error(r, p)
        skill = 1 - e / base if base else np.nan
        status = ""
        if label == "replica":
            status = "failing" if not skill > 0 else "not reproduced"
            if (
                part == "fresh"
                and len(days) >= 60
                and e <= 0.01
                and rho >= 0.9
                and skill > 0
            ):
                status = "pass"
        print(
            part,
            label,
            len(days),
            f"error {e:.2%} bias {residual.mean():.2%} max {abs(residual).max():.2%} correlation",
            extra,
            f"skill {skill:.2%}",
            status,
        )


def identify(scores: Array, params: Array) -> None:
    near = params[scores <= 1.1 * scores.min()]
    print("near / tried", len(near), len(scores))
    for j, col in enumerate(near.T):
        span = np.ptp(params[:, j])
        print(
            "lag" if j == 0 else f"weight {j}",
            col.min(),
            col.max(),
            "identified" if np.ptp(col) < span / 5 else "not identified",
        )
