"""Re-append runs that were collected but lost the race to publish.

The ledger is a hash chain, so a run written against an old tip cannot simply be rebased. Its
observations are kept, and everything derived from the history it was written against (record
ids, the chain, unchanged index fixings, document changes) is rebuilt against the new tip.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

from .collect import LARGE_CHANGE, Collector, report
from .documents import compare, load_documents
from .http import PoliteClient
from .models import Correction, Document, IndexValue, Price, SourceStatus, run_time
from .registry import Registry, load_registry
from .store import Ledger, RunBundle


def replay_run(
    source: Ledger, run_id: str, target: Ledger, registry: Registry, client: PoliteClient
) -> tuple[RunBundle, Collector]:
    manifest = source.manifest(run_id)
    started = manifest.started_at
    if tips := target.run_ids():
        started = max(started, run_time(tips[-1]) + timedelta(seconds=1))
    collector = Collector(registry, target, client, manifest.run_kind, started)
    bundle = collector.bundle
    bundle.finished_at = max(manifest.finished_at, started)
    bundle.code_commit = manifest.code_commit

    def own[R: (IndexValue, Price, Document, SourceStatus, Correction)](kind: type[R]) -> list[R]:
        return [row for row in source.read(kind, corrected=False) if row.run_id == run_id]

    kept: dict[str, tuple[int, list[str]]] = {}
    observations: list[IndexValue | Price] = [*own(IndexValue), *own(Price)]
    for ident in dict.fromkeys(row.source_id for row in observations):
        rows: list[IndexValue | Price] = []
        for row in observations:
            if row.source_id != ident:
                continue
            if isinstance(row, Price) and row.point_kind == "latest":
                row = replace(row, price_date=started.date())
            rows.append(row)
        kept[ident] = collector.keep(rows)

    full = {d.record_id: d for d in target.read(Document)}
    for doc in own(Document):
        old_id = doc.record_id
        if doc.same_as is not None:
            doc = replace(doc, same_as=None, sections=full[doc.same_as].sections)
        full[old_id] = doc
        current = replace(
            doc,
            record_id=f"do-{bundle.run_id}-{len(bundle.documents) + 1:05}",
            run_id=bundle.run_id,
        )
        saved, events = compare(current, collector.docs)
        bundle.documents.append(saved)
        bundle.document_changes.extend(events)

    for status in own(SourceStatus):
        if status.status in ("ok", "partial") and status.source_id in kept:
            count, large = kept[status.source_id]
            notes = [n for n in status.notes if not n.startswith(LARGE_CHANGE)]
            status = replace(status, rows=count, notes=notes + large)
        bundle.source_status.append(status)
    bundle.corrections.extend(own(Correction))
    target.write_run(bundle)
    return bundle, collector


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cit.replay")
    parser.add_argument("unpublished", type=Path, help="ledger holding only the unpublished runs")
    parser.add_argument("--ledger", type=Path, default=Path("data/ledger"))
    args = parser.parse_args(argv)
    registry = load_registry(Path("config"))
    documents = load_documents(Path("config/documents.toml"), registry)
    source = Ledger(args.unpublished, registry=registry)
    target = Ledger(args.ledger, registry=registry)
    if not (run_ids := source.run_ids()):
        raise ValueError("no unpublished run")
    client = PoliteClient()  # required by Collector; replaying makes no requests
    try:
        for run_id in run_ids:
            bundle, collector = replay_run(source, run_id, target, registry, client)
            report(bundle, collector.changes, documents)
    finally:
        client.close()
    if problems := target.verify():
        raise ValueError(str(problems[0]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
