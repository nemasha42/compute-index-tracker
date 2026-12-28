from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date, datetime

from .models import IndexValue, SourceStatus
from .registry import Registry
from .store import Ledger


@dataclass(frozen=True)
class Health:
    last_attempt: datetime | None = None
    last_success: datetime | None = None
    status: str = "not_collected"
    stale_since: datetime | None = None
    never_collected: bool = True
    publisher_stale: bool = False


def source_health(attempts: Iterable[SourceStatus]) -> dict[str, Health]:
    result: dict[str, Health] = {}
    for row in sorted(attempts, key=lambda r: r.started_at):
        prior = result.get(row.source_id, Health())
        success = row.status in ("ok", "partial")
        last = row.started_at if success else prior.last_success
        status = "not_collected" if row.status in ("disabled", "skipped_terms") else row.status
        result[row.source_id] = Health(
            row.started_at,
            last,
            status,
            None if success or status == "not_collected" else last,
            last is None,
        )
    return result


def health(ledger: Ledger, registry: Registry) -> dict[str, Health]:
    attempts = list(ledger.read(SourceStatus))
    result = source_health(attempts)
    runs = {s.source_id: s.run_id for s in attempts}
    latest: dict[tuple[str, str], date] = {}
    for row in ledger.read(IndexValue):
        if row.point_kind == "latest":
            key = row.index_id, row.run_id
            latest[key] = max(latest.get(key, row.as_of), row.as_of)
    for source in registry.sources.values():
        result.setdefault(source.id, Health())
    for index in registry.indices.values():
        state = result.get(index.source_id or "", Health())
        if state.last_attempt and state.status in ("ok", "partial"):
            stamp = latest.get((index.id, runs[index.source_id or ""]))
            state = replace(
                state,
                publisher_stale=stamp is None
                or (state.last_attempt.date() - stamp).days > index.max_age_days,
            )
        result[index.id] = state
    return result
