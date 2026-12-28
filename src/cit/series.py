from __future__ import annotations

from calendar import monthrange
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from statistics import median
from typing import get_args

from .models import IndexValue, Price, Region, ServiceType, Unit
from .registry import Registry

type Key = tuple[str, str, str, str]

# Whole-machine rentals. Serverless GPU-only charges exclude CPU and memory, so they are not the
# same product and never share a series with these.
VM_SERVICES: tuple[ServiceType, ...] = ("vm", "marketplace_offer")


@dataclass(frozen=True)
class IndexPoint:
    as_of: date
    value: Decimal
    first: Decimal
    restated: bool
    unit: Unit
    quality: str | None = None
    provider_count: int | None = None


def provisional(row: IndexValue) -> bool:
    """True for a month-to-date value, which would depend on when we happened to collect."""
    d = row.as_of
    return row.index_id == "gpurentalprices-grpi" and (
        d.day != monthrange(d.year, d.month)[1] or row.observed_at.date() <= d
    )


def index_series(rows: Iterable[IndexValue]) -> dict[str, list[IndexPoint]]:
    """Latest believed value of each fixing, among the rows given.

    For a point-in-time view pass only the rows known at the cutoff.
    """
    points: dict[str, dict[date, IndexPoint]] = defaultdict(dict)
    for r in sorted(rows, key=lambda r: (r.as_of, r.observed_at, r.record_id)):
        if provisional(r):
            continue
        series = points[r.index_id]
        old = series.get(r.as_of)
        first = old.first if old else r.value
        changed = old is not None and (old.restated or old.value != r.value)
        series[r.as_of] = IndexPoint(
            r.as_of, r.value, first, changed and r.as_of_basis == "shown", r.unit, r.quality, r.provider_count
        )
    return {key: list(values.values()) for key, values in points.items()}


def commitment_key(row: Price) -> str:
    return f"reserved_{row.term_months}m" if row.commitment == "reserved" else row.commitment


@dataclass(frozen=True)
class Offer:
    """What makes two prices of one provider comparable."""

    source_id: str
    provider_id: str
    service_type: str
    gpu_model: str
    gpu_count: int
    region: str
    region_text: str | None
    commitment: str
    statistic: str
    currency: str
    price_unit: str
    sku: str
    shape: str | None


def offer(row: Price) -> Offer:
    return Offer(
        row.source_id,
        row.provider_id,
        row.service_type,
        row.gpu_model,
        row.gpu_count,
        row.region,
        row.region_text,
        commitment_key(row),
        row.statistic,
        row.currency,
        row.price_unit,
        row.gpu_model_text,
        row.machine_shape,
    )


@dataclass(frozen=True)
class Revision:
    """A later report that disagrees with the price kept for that offer and date."""

    offer: Offer
    price_date: date
    kept: Decimal
    conflicting: Decimal
    conflicting_kind: str
    run_id: str


@dataclass(frozen=True)
class ProviderPoint:
    price_date: date
    value: Decimal
    provider_type: str
    offers: Mapping[Offer, Decimal] = field(default_factory=dict)


@dataclass(frozen=True)
class CellPoint:
    price_date: date
    level: Decimal
    providers: int
    chg: Decimal | None
    matched_providers: int
    matched_offers: int


class Series[P](dict[Key, list[P]]):
    excluded_rows: int
    revisions: list[Revision]

    def __init__(self) -> None:
        super().__init__()
        self.excluded_rows = 0
        self.revisions = []


def _rate(row: Price) -> Decimal:
    if row.usd_per_gpu_hour is None:
        raise ValueError("row without a USD rate")
    return row.usd_per_gpu_hour


def _resolve(rows: list[Price], revisions: list[Revision]) -> list[Price]:
    """Choose the rows that stand for each (offer, date).

    A directly observed (latest) price beats a historical backfill; within the same kind the
    newest run wins. Offers a later run does not mention are left as they were.
    """
    found: dict[tuple[Offer, date], list[Price]] = defaultdict(list)
    for row in rows:
        found[offer(row), row.price_date].append(row)
    kept: list[Price] = []
    for (identity, day), group in found.items():
        best = max((r.point_kind == "latest", r.run_id) for r in group)
        chosen = [r for r in group if (r.point_kind == "latest", r.run_id) == best]
        kept.extend(chosen)
        value = median(map(_rate, chosen))
        others: dict[tuple[str, str], list[Decimal]] = defaultdict(list)
        for r in group:
            if (r.point_kind == "latest", r.run_id) != best:
                others[r.run_id, r.point_kind].append(_rate(r))
        for (run_id, kind), values in sorted(others.items()):
            if (other := median(values)) != value:
                revisions.append(Revision(identity, day, value, other, kind, run_id))
    return kept


def exclusion(row: Price) -> str | None:
    if row.currency != "USD":
        return "non_usd"
    if row.commitment == "unknown":
        return "unknown_term"
    if row.statistic not in ("posted", "median"):
        return "statistic"
    if row.service_type not in VM_SERVICES:
        return "service_type"
    if row.usd_per_gpu_hour is None:
        return "unknown_rate"
    return None


def provider_series(rows: Iterable[Price], registry: Registry) -> Series[ProviderPoint]:
    result = Series[ProviderPoint]()
    selected = []
    for row in rows:
        if exclusion(row):
            result.excluded_rows += 1
            continue
        selected.append(row)
    groups: dict[tuple[Key, date], dict[Offer, list[Decimal]]] = defaultdict(
        lambda: defaultdict(list)
    )
    types = {}
    current = _resolve(selected, result.revisions)
    for r in sorted(current, key=lambda r: (r.price_date, r.run_id)):
        regions = ["any"]
        if r.region == "global":
            regions.extend(region for region in get_args(Region.__value__) if region != "unknown")
        elif r.region != "unknown":
            regions.append(r.region)
        for gpu in (r.gpu_model, registry.gpu_models[r.gpu_model].family):
            for region in regions:
                group = (r.provider_id, gpu, region, commitment_key(r)), r.price_date
                groups[group][offer(r)].append(_rate(r))
                types[group] = r.provider_type
    for (series_key, day), by_offer in sorted(groups.items(), key=lambda item: item[0]):
        result.setdefault(series_key, []).append(
            ProviderPoint(
                day,
                median(value for values in by_offer.values() for value in values),
                types[series_key, day],
                {identity: median(values) for identity, values in by_offer.items()},
            )
        )
    return result


def cell_series(rows: Iterable[Price], registry: Registry) -> Series[CellPoint]:
    """Cross-sectional level (all providers) and composition-controlled change.

    The change uses only offers present on both dates, so a listing that appears or disappears
    cannot look like a price move.
    """
    providers = provider_series(rows, registry)
    result = Series[CellPoint]()
    result.excluded_rows = providers.excluded_rows
    result.revisions = providers.revisions
    groups: dict[Key, dict[date, dict[str, ProviderPoint]]] = defaultdict(lambda: defaultdict(dict))
    for (provider, gpu, region, term), points in providers.items():
        for point in points:
            for category in (point.provider_type, "any"):
                groups[gpu, category, region, term][point.price_date][provider] = point
    for key, by_day in groups.items():
        previous: dict[str, ProviderPoint] = {}
        points_out: list[CellPoint] = []
        for day, current in sorted(by_day.items()):
            before: list[Decimal] = []
            after: list[Decimal] = []
            offers = 0
            if points_out and (day - points_out[-1].price_date).days <= 5:
                for name in sorted(previous.keys() & current.keys()):
                    old, new = previous[name].offers, current[name].offers
                    matched = old.keys() & new.keys()
                    if matched:
                        before.append(median(old[o] for o in matched))
                        after.append(median(new[o] for o in matched))
                        offers += len(matched)
            points_out.append(
                CellPoint(
                    day,
                    median(p.value for p in current.values()),
                    len(current),
                    median(after) - median(before) if after else None,
                    len(after),
                    offers,
                )
            )
            previous = current
        result[key] = points_out
    return result
