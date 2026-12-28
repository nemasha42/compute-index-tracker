from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from statistics import median
from typing import get_args

from .models import IndexValue, Price, Region
from .registry import Registry

type Key = tuple[str, str, str, str]


@dataclass(frozen=True)
class IndexPoint:
    as_of: date
    value: Decimal
    first: Decimal
    restated: bool


def index_series(rows: Iterable[IndexValue]) -> dict[str, list[IndexPoint]]:
    points: dict[str, dict[date, IndexPoint]] = defaultdict(dict)
    for r in sorted(rows, key=lambda r: (r.as_of, r.observed_at, r.record_id)):
        series = points[r.index_id]
        old = series.get(r.as_of)
        first = old.first if old else r.value
        changed = old is not None and (old.restated or old.value != r.value)
        series[r.as_of] = IndexPoint(r.as_of, r.value, first, changed and r.as_of_basis == "shown")
    return {key: list(values.values()) for key, values in points.items()}


def commitment_key(row: Price) -> str:
    return f"reserved_{row.term_months}m" if row.commitment == "reserved" else row.commitment


@dataclass(frozen=True)
class ProviderPoint:
    price_date: date
    value: Decimal
    provider_type: str


@dataclass(frozen=True)
class CellPoint:
    price_date: date
    level: Decimal
    providers: int
    chg: Decimal | None


class Series[P](dict[Key, list[P]]):
    excluded_rows: int = 0


def provider_series(rows: Iterable[Price], registry: Registry) -> Series[ProviderPoint]:
    result = Series[ProviderPoint]()
    latest_run: dict[tuple[str, date], str] = {}
    selected = []
    for row in rows:
        if (
            row.commitment == "unknown"
            or row.usd_per_gpu_hour is None
            or row.statistic not in ("posted", "median")
        ):
            result.excluded_rows += 1
            continue
        key = row.source_id, row.price_date
        latest_run[key] = max(latest_run.get(key, ""), row.run_id)
        selected.append(row)
    current = [r for r in selected if latest_run[r.source_id, r.price_date] == r.run_id]
    latest = {(r.provider_id, r.price_date) for r in current if r.point_kind == "latest"}
    groups: dict[tuple[Key, date], list[Decimal]] = defaultdict(list)
    types = {}
    for r in sorted(current, key=lambda r: (r.price_date, r.run_id)):
        if r.point_kind == "history" and (r.provider_id, r.price_date) in latest:
            continue
        regions = ["any"]
        if r.region == "global":
            regions.extend(region for region in get_args(Region.__value__) if region != "unknown")
        elif r.region != "unknown":
            regions.append(r.region)
        for gpu in (r.gpu_model, registry.gpu_models[r.gpu_model].family):
            for region in regions:
                group = (r.provider_id, gpu, region, commitment_key(r)), r.price_date
                if r.usd_per_gpu_hour is not None:
                    groups[group].append(r.usd_per_gpu_hour)
                types[group] = r.provider_type
    for (series_key, day), values in groups.items():
        result.setdefault(series_key, []).append(
            ProviderPoint(day, median(values), types[series_key, day])
        )
    return result


def cell_series(rows: Iterable[Price], registry: Registry) -> Series[CellPoint]:
    providers = provider_series(rows, registry)
    result = Series[CellPoint]()
    result.excluded_rows = providers.excluded_rows
    groups: dict[Key, dict[date, dict[str, Decimal]]] = defaultdict(lambda: defaultdict(dict))
    for (provider, gpu, region, term), points in providers.items():
        for point in points:
            for category in (point.provider_type, "any"):
                groups[gpu, category, region, term][point.price_date][provider] = point.value
    for key, by_day in groups.items():
        previous: dict[str, Decimal] = {}
        points_out: list[CellPoint] = []
        for day, prices in sorted(by_day.items()):
            matched = previous.keys() & prices.keys()
            change = None
            if matched and (day - points_out[-1].price_date).days <= 5:
                change = median(prices[p] for p in matched) - median(previous[p] for p in matched)
            points_out.append(CellPoint(day, median(prices.values()), len(prices), change))
            previous = prices
        result[key] = points_out
    return result
