from __future__ import annotations

import logging
import os
import re
import signal
import subprocess
import traceback
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import current_thread, main_thread
from time import monotonic
from types import FrameType
from typing import Literal

from .documents import DocumentConfig, capture, compare, load_documents, snapshot
from .http import HttpError, PoliteClient, RobotsDisallowed, SourceDeadlineExceeded
from .models import Document, DocumentChange, IndexValue, Price, RunKind, SchemaError, SourceStatus
from .registry import ConfigError, Registry, Source, load_registry
from .series import provisional
from .sources import ParseResult, representable
from .store import Ledger, RunBundle

LARGE_CHANGE = "change exceeds 60%: "


def now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def code_commit() -> str | None:
    """Commit of the checked-out code, for the run manifest.

    HEAD comes first: the Collect workflow checks out `main`, which can be newer than
    GITHUB_SHA. GITHUB_SHA covers a run without a git checkout.
    """
    try:
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True, timeout=10
        ).stdout.strip()
        problem = "git gave no commit id"
    except (OSError, subprocess.SubprocessError) as exc:
        head = ""
        problem = "git rev-parse failed: " + type(exc).__name__
    for found in (head, os.getenv("GITHUB_SHA", "").strip()):
        if re.fullmatch("[0-9a-f]{40}(?:[0-9a-f]{24})?", found):
            return found
    logging.getLogger(__name__).warning(
        "Code commit not recorded: %s and GITHUB_SHA is not set to a commit id", problem
    )
    return None


def gate(
    cfg: Source | None, doc: DocumentConfig | None = None
) -> Literal["disabled", "skipped_terms"] | None:
    if not cfg or not cfg.enabled or cfg.needs_browser or doc and not doc.enabled:
        return "disabled"
    if (
        cfg.terms_status not in ("permits", "silent")
        or doc
        and doc.terms_status not in ("permits", "silent")
    ):
        return "skipped_terms"
    return None


def key(row: IndexValue | Price) -> tuple[str, ...]:
    if isinstance(row, IndexValue):
        return (row.index_id,)
    return (
        row.source_id,
        row.provider_id,
        row.gpu_model,
        row.gpu_model_text,
        row.machine_shape or "",
        row.region,
        row.commitment,
        str(row.term_months),
        row.statistic,
        row.currency,
        row.price_unit,
        str(row.gpu_count),
        row.service_type,
    )


def amount(row: IndexValue | Price) -> Decimal:
    if isinstance(row, IndexValue):
        return row.value
    return row.usd_per_gpu_hour if row.usd_per_gpu_hour is not None else row.price


def interrupt_source(signum: int, frame: FrameType | None) -> None:
    raise SourceDeadlineExceeded


def disarm(armed: bool) -> None:
    if armed:
        signal.setitimer(signal.ITIMER_REAL, 0)


class Collector:
    def __init__(
        self,
        reg: Registry,
        ledger: Ledger,
        client: PoliteClient,
        run_kind: RunKind = "manual",
        started_at: datetime | None = None,
    ):
        self.stop_at = monotonic() + 1800
        self.reg = reg
        self.ledger = ledger
        self.client = client
        stamp = (started_at or now()).replace(microsecond=0)
        self.bundle = RunBundle(
            stamp.strftime("%Y%m%dT%H%M%SZ"), run_kind, stamp, stamp, code_commit()
        )
        self.docs = list(ledger.read(Document))
        self.changes = list(ledger.read(DocumentChange))
        # Latest value seen for each fixing, so that a revision back to an earlier value is kept.
        self.history: dict[tuple[str, date], tuple[str, str | None, int | None]] = {}
        self.previous: dict[tuple[str, ...], Decimal] = {}
        for iv in ledger.read(IndexValue):
            if provisional(iv):
                continue
            self.history[iv.index_id, iv.as_of] = (iv.value_text, iv.quality, iv.provider_count)
            if iv.point_kind == "latest":
                self.previous[key(iv)] = iv.value
        for price in ledger.read(Price):
            if price.point_kind == "latest":
                self.previous[key(price)] = amount(price)

    def accept(self, cfg: Source, result: ParseResult) -> tuple[int | None, list[str], bool]:
        accepted: list[Price | IndexValue] = []
        notes = list(dict.fromkeys(result.skipped))[:10]
        if result.skipped:
            notes.append(f"{len(result.skipped)} skipped")
        if result.ignored:
            notes.append(f"{result.ignored} out of scope")
        rejected = 0
        for row in result.rows:
            try:
                if row.source_id != cfg.id:
                    raise SchemaError("source")
                if isinstance(row, Price) and row.point_kind == "latest":
                    row = replace(row, price_date=self.bundle.started_at.date())
                record = replace(
                    row,
                    record_id=f"{'pr' if isinstance(row, Price) else 'iv'}-{self.bundle.run_id}-00001",
                    run_id=self.bundle.run_id,
                )
                record.from_json(record.to_json())
                if isinstance(row, Price) != (cfg.kind == "price"):
                    raise SchemaError("source kind")
                self.reg.validate_observation(record)
                if isinstance(row, Price):
                    rate = row.usd_per_gpu_hour
                    if rate is not None and not Decimal("0.01") <= rate <= 200:
                        raise SchemaError("rate")
                elif not representable(row.value, row.unit) or (
                    row.as_of > self.bundle.started_at.date() + timedelta(days=1)
                ):
                    raise SchemaError("fixing")
                accepted.append(row)
            except (ValueError, ArithmeticError) as exc:
                rejected += 1
                if rejected == 1:
                    notes.append("rejected invalid observation: " + type(exc).__name__)
        if rejected:
            notes.append(f"{rejected} rejected")
        if len(accepted) < cfg.min_rows:
            return None, notes, False
        truncated = cfg.kind == "price" and len(accepted) > 2000
        if truncated:
            notes.append(f"first 2000 of {len(accepted)} prices")
            accepted = accepted[:2000]
        count, changes = self.keep(accepted)
        notes.extend(changes)
        return count, notes, bool(result.skipped or rejected or truncated)

    def keep(self, accepted: Sequence[Price | IndexValue]) -> tuple[int, list[str]]:
        """Add validated rows that say something new; note unusually large moves."""
        count = 0
        notes: list[str] = []
        for item in accepted:
            previous = self.previous.get(key(item))
            if (
                item.point_kind == "latest"
                and previous is not None
                and previous > 0
                and abs(amount(item) - previous) > previous * Decimal("0.60")
            ):
                note = LARGE_CHANGE + "/".join(key(item))
                if note not in notes:
                    notes.append(note)
            if isinstance(item, IndexValue):
                fixing = item.index_id, item.as_of
                signature = (item.value_text, item.quality, item.provider_count)
                if item.point_kind == "history" and self.history.get(fixing) == signature:
                    continue
                self.history[fixing] = signature
                self.bundle.index_values.append(item)
            else:
                self.bundle.prices.append(item)
            count += 1
        return count, notes

    def attempt(self, ident: str, cfg: Source | None, doc: DocumentConfig | None = None) -> None:
        started = self.bundle.started_at
        status = SourceStatus(
            source_id=ident,
            status="disabled",
            error_class=None,
            message=None,
            http_status=None,
            rows=0,
            notes=[],
            started_at=started,
            finished_at=started,
        )
        blocked = gate(cfg, doc)
        if blocked or not cfg:
            self.bundle.source_status.append(replace(status, status=blocked or "disabled"))
            return
        # A wall-clock limit as well as the client's own checks: a response that trickles in,
        # or a parser that hangs, must still leave the job time to save what it has.
        alarm = current_thread() is main_thread() and hasattr(signal, "setitimer")
        previous = signal.getsignal(signal.SIGALRM) if alarm else None
        try:
            remaining = min(cfg.budget_seconds, self.stop_at - monotonic())
            if remaining <= 0:
                raise SourceDeadlineExceeded
            if alarm:
                signal.signal(signal.SIGALRM, interrupt_source)
                signal.setitimer(signal.ITIMER_REAL, remaining)
            self.client.start_source(remaining)
            if doc:
                current = snapshot(self.client, doc)
                self.client.check()
                disarm(alarm)  # never interrupt once the bundle is being changed
                current = replace(
                    current,
                    record_id=f"do-{self.bundle.run_id}-{len(self.bundle.documents) + 1:05}",
                    run_id=self.bundle.run_id,
                )
                saved, events = compare(current, self.docs)
                self.bundle.documents.append(saved)
                self.bundle.document_changes.extend(events)
                status = replace(
                    status,
                    status="ok" if saved.http_status == 200 else "failed",
                    rows=1,
                    http_status=saved.http_status,
                    message=None if saved.http_status == 200 else "document unavailable",
                )
            else:
                module = import_module(".sources." + cfg.id.replace("-", "_"), package="cit")
                pages = module.fetch(self.client, cfg)
                result: ParseResult = module.parse(pages, cfg, self.reg)
                if any(r.parser_version != module.PARSER_VERSION for r in result.rows):
                    raise SchemaError("parser_version")
                self.client.check()
                disarm(alarm)
                rows, notes, partial = self.accept(cfg, result)
                if rows is None:
                    status = replace(
                        status,
                        status="failed",
                        http_status=200,
                        message="page layout may have changed",
                        notes=notes,
                    )
                else:
                    status = replace(
                        status,
                        status="partial" if partial else "ok",
                        rows=rows,
                        http_status=200,
                        notes=notes,
                    )
        except Exception as exc:  # noqa: BLE001 - isolate this source and preserve the run
            disarm(alarm)
            name = type(exc).__name__
            logging.getLogger(__name__).error(
                "Collection failed for %s (%s)\n%s",
                ident,
                name,
                "".join(traceback.format_tb(exc.__traceback__)),
            )
            status = replace(
                status,
                status="skipped_robots" if isinstance(exc, RobotsDisallowed) else "failed",
                error_class=name,
                message="collection failed: " + name,
                http_status=exc.status if isinstance(exc, HttpError) else None,
            )
        finally:
            disarm(alarm)
            if alarm and previous is not None:
                signal.signal(signal.SIGALRM, previous)
        self.bundle.source_status.append(replace(status, finished_at=max(started, now())))

    def run(self, documents: dict[str, DocumentConfig], only: set[str] | None = None) -> RunBundle:
        if only and only - self.reg.sources.keys() - {"doc:" + i for i in documents}:
            raise ConfigError("unknown source")
        for cfg in self.reg.sources.values():
            if not only or cfg.id in only:
                self.attempt(cfg.id, cfg)
        for doc in documents.values():
            if not only or "doc:" + doc.id in only:
                self.attempt("doc:" + doc.id, doc.owner(self.reg), doc)
        self.bundle.finished_at = max(now(), self.bundle.started_at)
        self.ledger.write_run(self.bundle)
        return self.bundle


def report(
    bundle: RunBundle, events: list[DocumentChange], docs: dict[str, DocumentConfig]
) -> None:
    lines = ["source status rows message"]
    for s in bundle.source_status:
        lines.append(
            f"{s.source_id} {s.status} {s.rows} "
            + " | ".join([s.message or "", *s.notes]).strip(" |")
        )
    print("\n".join(lines))
    if path := os.getenv("GITHUB_STEP_SUMMARY"):
        needed = set()
        terms = set()
        for event in events + bundle.document_changes:
            doc = docs.get(event.doc_id)
            if not doc:
                continue
            if event.change_type == "unavailable":
                needed.discard(doc.id)
            if event.change_type in ("changed", "first_seen", "available_again", "rebaselined"):
                needed.add(doc.id)
            if (
                doc.kind == "terms"
                and event.change_type == "changed"
                and event.new_record_id[3:11] >= doc.terms_checked_on.strftime("%Y%m%d")
            ):
                terms.add(doc.id)
        with Path(path).open("a") as file:
            file.write("\n~~~\n" + "\n".join(lines) + "\n~~~\n")
            file.write(
                "Capture: "
                + (", ".join(sorted(needed)) or "none")
                + "\n\nTerms changed since review: "
                + (", ".join(sorted(terms)) or "none")
                + "\n"
            )


def command(
    root: Path,
    *,
    dry_run: bool = False,
    only: list[str] | None = None,
    run_kind: RunKind = "manual",
    capture_docs: bool = False,
    doc_id: str | None = None,
    client: PoliteClient | None = None,
) -> int:
    reg = load_registry(Path("config"))
    docs = load_documents(Path("config/documents.toml"), reg)
    if capture_docs and "CI" in os.environ:
        raise ConfigError("capture refused in CI")
    http = client or PoliteClient()
    try:
        if capture_docs:
            if doc_id and doc_id not in docs:
                raise ConfigError("unknown document")
            for doc in docs.values():
                if doc_id and doc.id != doc_id:
                    continue
                owner = doc.owner(reg)
                if gate(owner, doc) or not owner:
                    if doc_id:
                        raise ConfigError("document disabled")
                    continue
                http.start_source(owner.budget_seconds)
                print(capture(http, doc))
            return 0
        with TemporaryDirectory() as temp:
            ledger = Ledger(Path(temp) / "ledger" if dry_run else root, registry=reg)
            if problems := ledger.verify():
                raise ValueError(str(problems[0]))
            collector = Collector(reg, ledger, http, run_kind)
            bundle = collector.run(docs, set(only or []))
            report(bundle, collector.changes, docs)
            if problems := ledger.verify():
                raise ValueError(str(problems[0]))
            return 0
    finally:
        if client is None:
            http.close()
