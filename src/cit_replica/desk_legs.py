"""Desk inputs, with calendar-day expiry."""

import datetime as dt
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from statistics import median

import numpy as np

from .desk_diagnostics import HYPERSCALERS, MARKETPLACES

MAXIMUM = {"H100": 0.35, "H200": 0.30, "B200": 0.40, "B300": 0.25}


@dataclass(frozen=True)
class Leg:
    value: float
    vendors: int = 0
    trades: int = 0
    carried: bool = False


def trade_weight(n: int, index: str, form: str = "U9a", k: float = 10) -> float:
    high = MAXIMUM[index.removeprefix("DESK")]
    if form == "U9a":
        w = 0.1 + (high - 0.1) * (n - 2) / (k - 2)
    elif form == "U9b":
        w = 0.1 if n < 5 else (0.1 + high) / 2 if n < 10 else high
    elif form == "U9c":
        w = n / (n + k)
    else:
        raise ValueError(form)
    return min(high, max(0.1, w))


def carry(days: Sequence[dt.date], legs: list[Leg], limit: int) -> list[Leg]:
    last = None
    for i, (day, leg) in enumerate(zip(days, legs, strict=True)):
        if np.isfinite(leg.value):
            last = (day, leg.value)
        elif last and (day - last[0]).days <= limit:
            legs[i] = Leg(last[1], leg.vendors, leg.trades, True)
    return legs


def trade_leg(
    days: Sequence[dt.date], trades: Sequence[tuple[dt.date, float, float]]
) -> list[Leg]:
    legs = []
    for day in days:
        window = [(p, w) for d, p, w in trades if 0 <= (day - d).days < 14 and w > 0]
        value = (
            sum(p * w for p, w in window) / sum(w for _, w in window)
            if len(window) >= 2
            else np.nan
        )
        legs.append(Leg(value, trades=len(window)))
    return carry(days, legs, 60)


def capped(weights: np.ndarray) -> np.ndarray:
    """Proportional redistribution across active vendors, including zero-weight fallbacks."""
    result = np.zeros_like(weights, dtype=float)
    active = weights >= 0
    while active.any():
        raw = np.where(active, weights, 0.0)
        raw = np.where(raw.sum(-1, keepdims=True) > 0, raw, active)
        share = (
            raw
            * (1 - result.sum(-1, keepdims=True))
            / np.maximum(raw.sum(-1, keepdims=True), 1e-30)
        )
        over = share > 0.4
        result += np.where(over, 0.4, np.where(over.any(-1, keepdims=True), 0, share))
        active = active & ~over & over.any(-1, keepdims=True)
    return result


def list_leg(
    days: Sequence[dt.date],
    rows: Sequence[dict[str, str]],
    family: str,
    weights: Mapping[str, float],
    factors: Mapping[str, float],
    term: str = "on_demand",
) -> list[Leg]:
    groups: dict[tuple[dt.date, str], list[float]] = {}
    sources: dict[str, str] = {}
    for row in rows:
        vendor = row["provider"].lower()
        model = row["gpu_model"]
        region = row["region"].lower()
        if (
            vendor not in weights
            or vendor in HYPERSCALERS | MARKETPLACES
            or row["term"] != term
            or not region.startswith(("us-", "us_"))
            and region not in ("", "us", "none")
        ):
            continue
        if model.split("-")[0] not in {family, "G" + family} or model not in factors:
            continue
        if sources.setdefault(vendor, row["source"]) != row["source"]:
            raise ValueError("mixed collectors")
        day = dt.date.fromisoformat(row["observed_date"])
        try:
            price = float(row["usd_per_gpu_hour"])
        except ValueError as error:
            raise ValueError(f"invalid price for {vendor}") from error
        if np.isfinite(price) and price > 0:
            groups.setdefault((day, vendor), []).append(price * factors[model])
    legs = []
    for day in days:
        live = [v for v in weights if (day, v) in groups]
        value = np.nan
        if len(live) >= 3:
            value = float(
                capped(np.array([weights[v] for v in live]))
                @ [median(groups[day, v]) for v in live]
            )
        legs.append(Leg(value, len(live)))
    return carry(days, legs, 7)


def blend_legs(
    lists: Sequence[Leg], trades: Sequence[Leg], index: str, form: str, k: float = 10
) -> np.ndarray:
    """Use the surviving leg alone on expiry. Freeze the count during trade carry."""
    blend = []
    weight = 0.1
    for listing, trade in zip(lists, trades, strict=True):
        if not trade.carried:
            weight = trade_weight(trade.trades, index, form, k)
        if not np.isfinite(trade.value):
            blend.append(listing.value)
        elif not np.isfinite(listing.value):
            blend.append(trade.value)
        else:
            blend.append((1 - weight) * listing.value + weight * trade.value)
    return np.array(blend)
