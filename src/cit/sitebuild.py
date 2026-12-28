from __future__ import annotations

import csv
import json
import shutil
import time
import tomllib
from collections import Counter, defaultdict
from dataclasses import fields
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx

from .documents import load_documents
from .health import health, source_health
from .models import (
    Correction,
    Document,
    DocumentChange,
    IndexValue,
    Price,
    Record,
    SourceStatus,
    encode,
    run_time,
)
from .registry import Registry, load_registry
from .series import VM_SERVICES, cell_series, index_series, provider_series
from .store import Ledger

type Row = dict[str, Any]


def save(path: Path, **content: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(encode({"schema": 1, **content}), allow_nan=False, indent=2)
    path.write_text(data + "\n", encoding="utf8")


def number(value: Decimal | None) -> float | None:
    if value is None:
        return None
    return float(round(value, 6))


def downloads(ledger: Ledger, data: Path) -> None:
    folder = data / "downloads"
    folder.mkdir()
    corrections = {c.target_record_id: c.action for c in ledger.read(Correction)}
    counts = {}
    types: dict[str, type[Record]] = {
        "index_values": IndexValue,
        "prices": Price,
        "document_changes": DocumentChange,
        "source_status": SourceStatus,
        "corrections": Correction,
    }
    for name, kind in types.items():
        counts[name] = 0
        with (folder / f"{name}.csv").open("w", newline="", encoding="utf8") as stream:
            writer = csv.writer(stream)
            writer.writerow([f.name for f in fields(kind)] + ["corrected", "voided"])
            for row in ledger.read(kind, corrected=False):
                cells = []
                for key, value in row.to_json().items():
                    if isinstance(value, (list, dict)):
                        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
                    if (
                        isinstance(value, str)
                        and value.startswith(("=", "+", "-", "@", "\t", "\r"))
                        and not isinstance(getattr(row, key), Decimal)
                    ):
                        value = "'" + value
                    cells.append(value)
                action = corrections.get(row.record_id)
                writer.writerow([*cells, action == "replace", action == "void"])
                counts[name] += 1
    save(folder / "index.json", counts=counts)


def prices(rows: list[Price], reg: Registry, data: Path, dates: list[str]) -> None:
    providers = provider_series(rows, reg)
    groups: dict[tuple[str, str, str, str], list[str]] = defaultdict(list)
    listings: dict[str, list[Row]] = defaultdict(list)
    for (pid, gpu, region, term), points in sorted(providers.items()):
        category = points[0].provider_type
        for group in (category, "any"):
            groups[gpu, group, region, term].append(pid)
        listings[gpu].append(
            {
                "id": pid,
                "name": reg.providers[pid].name,
                "type": category,
                "region": region,
                "term": term,
                "points": [{"d": p.price_date, "v": number(p.value)} for p in points],
            }
        )
    cells: dict[str, list[Row]] = defaultdict(list)
    for key, values in sorted(cell_series(rows, reg).items()):
        gpu, category, region, term = key
        cells[gpu].append(
            {
                "type": category,
                "region": region,
                "term": term,
                "providers": groups[key],
                "points": [
                    {
                        "d": p.price_date,
                        "v": number(p.level),
                        "n": p.providers,
                        "chg": number(p.chg),
                    }
                    for p in values
                ],
            }
        )
    files = []
    for gpu, items in cells.items():
        if Path(gpu).name != gpu or gpu == "index":
            raise ValueError("invalid GPU key")
        path = f"prices/{gpu}.json"
        days = sorted({p["d"] for c in items for p in c["points"]})
        files.append(
            {
                "gpu": gpu,
                "path": path,
                "name": reg.gpu_models[gpu].name if gpu in reg.gpu_models else gpu.upper(),
                "cells": len(items),
                "first": days[0],
                "last": days[-1],
            }
        )
        save(data / path, gpu=gpu, run_dates=dates, cells=items, providers=listings[gpu])
    save(data / "prices/index.json", files=files)


def documents(ledger: Ledger, reg: Registry, data: Path) -> None:
    snapshots = {r.doc_id: r for r in ledger.read(Document)}
    attempts = {r.source_id: r for r in ledger.read(SourceStatus)}
    events = list(ledger.read(DocumentChange))[::-1]
    changes = [
        {
            "date": run_time(r.run_id).date(),
            "doc_id": r.doc_id,
            "change_type": r.change_type,
            "summary": r.summary,
            "sections": r.sections,
        }
        for r in events
    ]
    docs = []
    flags: set[str] = set()
    for cfg in load_documents(Path("config/documents.toml"), reg).values():
        last = snapshots.get(cfg.id)
        attempt = attempts.get("doc:" + cfg.id)
        event = next((e for e in events if e.doc_id == cfg.id), None)
        day = run_time(event.run_id).date() if event else None
        failed = attempt and attempt.status != "ok" and (not last or attempt.run_id >= last.run_id)
        if (
            last
            and last.http_status in (404, 410)
            and (not attempt or last.run_id >= attempt.run_id)
        ):
            status = "unavailable"
        elif failed or not last:
            status = "failed"
        else:
            status = "changed" if event and event.run_id == last.run_id else "unchanged"
        needs = bool(
            day
            and cfg.kind == "methodology"
            and event
            and event.change_type != "unavailable"
            and not (
                Path("methodology")
                / (cfg.index_id or cfg.id)
                / str(day)
                / ("original." + cfg.format)
            ).is_file()
        )
        if (
            cfg.kind == "terms"
            and cfg.source_id
            and any(
                e.doc_id == cfg.id
                and e.change_type == "changed"
                and run_time(e.run_id).date() >= cfg.terms_checked_on
                for e in events
            )
        ):
            flags.add(cfg.source_id)
        docs.append(
            {
                "doc_id": cfg.id,
                "index_id": cfg.index_id,
                "source_id": cfg.source_id,
                "kind": cfg.kind,
                "url": cfg.url,
                "archive_url": cfg.archive_url,
                "last_checked": attempt.started_at
                if attempt
                else last.retrieved_at
                if last
                else None,
                "last_changed": day,
                "status": status,
                "raw_sha256": last.raw_sha256 if last else None,
                "needs_capture": needs,
            }
        )
    save(data / "methodology.json", documents=docs, changes=changes)
    states = source_health(ledger.read(SourceStatus))
    sources = []
    for s in reg.sources.values():
        state = states.get(s.id)
        if not s.enabled or s.terms_status not in {"permits", "silent"}:
            reason = s.terms_note
        elif s.needs_browser:
            reason = "Browser required"
        else:
            reason = "No attempt recorded"
        sources.append(
            {
                "id": s.id,
                "name": reg.providers[s.provider_id].name if s.provider_id else s.id,
                "kind": s.kind,
                "reason": reason,
                "status": states[s.id].status if s.id in states else "not_collected",
                "last_attempt": state.last_attempt if state else None,
                "last_success": state.last_success if state else None,
                "stale_since": state.stale_since if state else None,
                "never_collected": not state or state.never_collected,
                "message": attempts[s.id].message if s.id in attempts else None,
                "terms_status": s.terms_status,
                "terms_checked_on": s.terms_checked_on,
                "terms_changed_since_review": s.id in flags,
            }
        )
    excluded = Counter({"non_usd": 0, "unknown_term": 0, "statistic": 0, "service_type": 0})
    for p in ledger.read(Price):
        if p.currency != "USD":
            excluded["non_usd"] += 1
        elif p.commitment == "unknown":
            excluded["unknown_term"] += 1
        elif p.statistic not in ("posted", "median"):
            excluded["statistic"] += 1
        elif p.service_type not in VM_SERVICES:
            excluded["service_type"] += 1
    save(
        data / "health.json",
        sources=sources,
        excluded_rows=excluded,
        documents_needing_capture=[d["doc_id"] for d in docs if d["needs_capture"]],
    )


def build_site(ledger: Ledger, out: Path) -> None:
    from .regression import check_outputs, regress

    config = Path("config")
    reg = load_registry(config)
    check_outputs(ledger.root, [out])
    if (
        out.is_symlink()
        or Path.cwd().resolve().is_relative_to(out.resolve())
        or out.resolve().is_relative_to(Path(".git").resolve())
        or out.resolve().is_relative_to(Path("site").resolve())
        or out.resolve().is_relative_to(config.resolve())
        or any(
            p.resolve().is_relative_to(out.resolve()) for p in (ledger.root, config, Path("site"))
        )
    ):
        raise ValueError("unsafe site output")
    if out.exists():
        if out.name != "_site" and any(out.iterdir()) and not (out / "data/meta.json").is_file():
            raise ValueError("output contains unrelated files")
        shutil.rmtree(out)
    shutil.copytree("site/static", out)
    data = out / "data"
    runs = ledger.collection_runs()
    last = runs[-1] if runs else None
    save(
        data / "meta.json",
        generated_at=datetime.now(UTC),
        last_run_id=last,
        last_run_at=run_time(last) if last else None,
        first_run_at=run_time(runs[0]) if runs else None,
        run_count=len(runs),
        code_commit=ledger._manifest(last).code_commit if last else None,
        max_expected_gap_days=5,
    )
    states = health(ledger, reg)
    values = list(ledger.read(IndexValue))
    latest = {
        v.index_id: v for v in sorted(values, key=lambda v: (v.as_of, v.observed_at, v.record_id))
    }
    indices = []
    for i in reg.indices.values():
        v = latest.get(i.id)
        h = states[i.id]
        indices.append(
            {
                "id": i.id,
                "name": i.name,
                "publisher": i.publisher,
                "source_id": i.source_id,
                "gpu_family": i.gpu_family,
                "unit": i.unit,
                "frequency": i.frequency,
                "max_age_days": i.max_age_days,
                "input_type": i.input_type,
                "region": i.region,
                "commitment_key": i.commitment_key,
                "homepage_url": i.homepage_url,
                "summary": i.summary,
                "collected": i.source_id is not None and reg.sources[i.source_id].enabled,
                "not_collected_reason": i.not_collected_reason,
                "latest": {
                    "value_text": v.value_text,
                    "value": number(v.value),
                    "as_of": v.as_of,
                    "observed_at": v.observed_at,
                    "source_url": v.source_url,
                }
                if v
                else None,
                "stale_since": h.stale_since,
                "never_collected": v is None,
                "publisher_stale": h.publisher_stale,
            }
        )
    save(data / "indices.json", indices=indices)
    save(
        data / "index_series.json",
        series={
            key: [
                dict(
                    d=p.as_of,
                    v=number(p.value),
                    **({"first": number(p.first), "restated": True} if p.restated else {}),
                )
                for p in points
            ]
            for key, points in index_series(values).items()
        },
    )
    prices(
        list(ledger.read(Price)), reg, data, sorted({run_time(r).date().isoformat() for r in runs})
    )
    documents(ledger, reg, data)
    contracts = tomllib.loads((config / "contracts.toml").read_text())["contract"]
    for c in contracts:
        for field in [
            "code",
            "index_id",
            "index_name",
            "status_date",
            "contract_size",
            "quote_unit",
            "settlement_rule",
            "listed_months",
            "first_trade_date",
            "volume_note",
            "open_interest_note",
        ]:
            c.setdefault(field, None)
        if c["index_id"] is not None and c["index_id"] not in reg.indices:
            raise ValueError(f"unregistered contract index {c['index_id']}")
        if not c.get("sources"):
            raise ValueError(f"missing contract sources for {c['id']}")
    save(data / "futures.json", contracts=contracts)
    downloads(ledger, data)
    regress(ledger, reg, None, data / "regression.json")


def check_site(url: str, expected: str | None) -> None:
    if expected == "empty":
        expected = None
    deadline = time.monotonic() + 180
    with httpx.Client(base_url=url.rstrip("/") + "/", timeout=5) as client:
        while True:
            try:
                for page in ("index", "basis", "futures", "methodology", "data"):
                    if time.monotonic() >= deadline:
                        raise ValueError("site check timed out")
                    if client.get(page + ".html").status_code != 200:
                        raise ValueError(page)
                for name in ("meta", "indices", "index_series"):
                    if time.monotonic() >= deadline:
                        raise ValueError("site check timed out")
                    payload = client.get(f"data/{name}.json").raise_for_status().json()
                    if (
                        not isinstance(payload, dict)
                        or payload.get("schema") != 1
                        or (
                            name == "meta"
                            and ("last_run_id" not in payload or payload["last_run_id"] != expected)
                        )
                    ):
                        raise ValueError(name)
                return
            except (ValueError, httpx.HTTPError) as exc:
                if time.monotonic() + 5 >= deadline:
                    raise ValueError(f"site check failed: {exc}") from exc
                time.sleep(5)
