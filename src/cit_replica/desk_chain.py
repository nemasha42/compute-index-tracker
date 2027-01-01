"""Compute Desk: the disclosed last steps (cap, then smoothing), forwards and backwards.

Published value P, capped blend C, uncapped blend B, on publication days t:
    C[t] = B[t] limited to C[t-1] * (1 +/- cap)
    P[t] = weight * C[t] + (1 - weight) * P[t-1]
Because every P is known, C can be recovered from P without knowing any input.
"""

import csv
import datetime as dt
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]
CapReference = Literal["blend", "published"]

SMOOTHING_WEIGHT = 0.3
DAILY_CAP = 0.1
SERIES = ("DESKH100", "DESKH200", "DESKB200", "DESKB300")


@dataclass(frozen=True)
class Published:
    """One published series. `half_width` is the largest reading error of a value."""

    name: str
    dates: tuple[dt.date, ...]
    values: Array
    half_width: float

    def between(self, start: dt.date, end: dt.date) -> "Published":
        keep = [i for i, day in enumerate(self.dates) if start <= day <= end]
        return Published(
            self.name,
            tuple(self.dates[i] for i in keep),
            self.values[keep],
            self.half_width,
        )


def read_values(path: Path) -> dict[str, dict[dt.date, float]]:
    """Read a private values file; only the four index names, not quoted single values."""
    found: dict[str, dict[dt.date, float]] = {}
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if row["series"] not in SERIES:
                continue
            try:
                value = float(row["value"])
            except ValueError as error:
                raise ValueError(f"{path}: bad value on {row['date']}") from error
            found.setdefault(row["series"], {})[dt.date.fromisoformat(row["date"])] = (
                value
            )
    return found


def four_decimals(raw: dict[dt.date, float], name: str) -> Published:
    """Values rounded to 0.0001."""
    dates = tuple(sorted(raw))
    return Published(name, dates, np.array([raw[d] for d in dates]), 0.00005)


def cut_to_cents(raw: dict[dt.date, float], name: str) -> Published:
    """Values cut (not rounded) to 0.01; the middle of the possible range is used."""
    dates = tuple(sorted(raw))
    return Published(name, dates, np.array([raw[d] for d in dates]) + 0.005, 0.005)


def invert_smoothing(published: Array, weight: float = SMOOTHING_WEIGHT) -> Array:
    """Capped blend for every day except the first."""
    if not 0 < weight <= 1:
        raise ValueError("weight must be in (0, 1]")
    return (published[1:] - (1 - weight) * published[:-1]) / weight


def ratio_tolerance(
    level: Array, half_width: float, weight: float = SMOOTHING_WEIGHT
) -> Array:
    """Largest error of C[t]/C[t-1] - 1 that reading error alone can cause."""
    return 2.0 * half_width * (2 - weight) / weight / level


def apply_chain(
    blend: Array,
    seed_published: float,
    seed_blend: float,
    weight: float = SMOOTHING_WEIGHT,
    cap: float = DAILY_CAP,
    reference: CapReference = "blend",
) -> tuple[Array, Array]:
    """Run cap and smoothing forwards. Returns (published, capped blend).

    After the seeds only the replica's own past is used, never a published value.
    """
    published = np.empty(len(blend))
    capped = np.empty(len(blend))
    last_published, last_capped = seed_published, seed_blend
    for i, value in enumerate(blend):
        base = last_capped if reference == "blend" else last_published
        last_capped = float(min(max(value, base * (1 - cap)), base * (1 + cap)))
        last_published = weight * last_capped + (1 - weight) * last_published
        capped[i], published[i] = last_capped, last_published
    return published, capped


def weight_interval_from_cap_hit(
    published: Array, sign: int, half_width: float, cap: float = DAILY_CAP
) -> tuple[float, float]:
    """Smoothing weights for which three published values are exactly one cap-sized step.

    `published` is (P[t-2], P[t-1], P[t]); the grid step is 0.0001.
    """
    grid = np.arange(0.05, 1.0, 0.0001)
    first = (published[1] - (1 - grid) * published[0]) / grid
    second = (published[2] - (1 - grid) * published[1]) / grid
    miss = np.abs(second / first - 1 - sign * cap)
    fits = grid[miss <= 2.0 * half_width * (2 - grid) / grid / first]
    if len(fits) == 0:
        return float("nan"), float("nan")
    return float(fits[0]), float(fits[-1])


def publication_days(dates: tuple[dt.date, ...]) -> list[dt.date]:
    # Observed GX closures within Track 1, including the two extended holidays.
    closed = {
        "2025-11-27",
        "2025-11-28",
        "2025-12-25",
        "2025-12-26",
        "2026-01-01",
        "2026-01-19",
        "2026-02-16",
        "2026-04-03",
        "2026-05-25",
        "2026-06-19",
        "2026-07-03",
        "2026-09-07",
        "2026-11-26",
        "2026-11-27",
    }
    if not dates:
        return []
    observed = set(dates)
    return [
        d
        for d in np.arange(
            str(dates[0]), str(dates[-1] + dt.timedelta(days=1)), dtype="datetime64[D]"
        ).astype(object)
        if d in observed or (d.weekday() < 5 and str(d) not in closed)
    ]
