from __future__ import annotations

import hashlib
import json
import os
import shutil
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from datetime import datetime
from pathlib import Path
from typing import Any

from .models import (
    PREFIX,
    Correction,
    Document,
    DocumentChange,
    IndexValue,
    Model,
    Price,
    Record,
    RunKind,
    SchemaError,
    SourceStatus,
    run_time,
)
from .registry import Registry


class AppendOnlyError(ValueError):
    """Run cannot be appended."""


@dataclass(frozen=True)
class Violation:
    path: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


@dataclass
class RunBundle:
    run_id: str
    run_kind: RunKind
    started_at: datetime
    finished_at: datetime
    code_commit: str | None = None
    index_values: list[IndexValue] = field(default_factory=list)
    prices: list[Price] = field(default_factory=list)
    documents: list[Document] = field(default_factory=list)
    document_changes: list[DocumentChange] = field(default_factory=list)
    source_status: list[SourceStatus] = field(default_factory=list)
    corrections: list[Correction] = field(default_factory=list)


FILES: dict[type[Record], str] = dict(
    zip(
        PREFIX,
        ("index_values", "prices", "documents", "document_changes", "source_status", "corrections"),
        strict=True,
    )
)


@dataclass(frozen=True)
class FileInfo(Model):
    sha256: str
    rows: int


@dataclass(frozen=True)
class Manifest(Model):
    schema_version: int
    run_id: str
    run_kind: RunKind
    started_at: datetime
    finished_at: datetime
    code_commit: str | None
    prev_run_id: str | None
    prev_manifest_sha256: str | None
    files: dict[str, FileInfo]

    def validate(self) -> None:
        if self.schema_version != 1:
            raise SchemaError("schema_version")
        if run_time(self.run_id) != self.started_at or self.finished_at < self.started_at:
            raise SchemaError("run_id / started_at / finished_at")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def line(data: dict[str, Any]) -> bytes:
    return (
        json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode()


def check_target(row: Correction, targets: dict[str, Record]) -> None:
    target = targets.get(row.target_record_id)
    if target is None:
        raise SchemaError("missing correction target")
    if not isinstance(target, (IndexValue, Price)):
        raise SchemaError("target not correctable")
    if target.run_id >= row.run_id:
        raise SchemaError("target must be from earlier run")
    row.apply(target)


class Ledger:
    def __init__(self, root: Path, *, registry: Registry | None = None) -> None:
        self.registry = registry
        self.root = root

    def run_ids(self) -> list[str]:
        return sorted(p.name for p in self.root.glob("*/*") if p.is_dir())

    def _path(self, rid: str) -> Path:
        return self.root / rid[:4] / rid

    def write_run(self, bundle: RunBundle) -> Path:
        rid = bundle.run_id
        run_time(rid)
        dest = self._path(rid)
        stage = self.root.parent / ".staging" / rid
        stage.parent.mkdir(parents=True, exist_ok=True)
        try:
            stage.mkdir()
        except FileExistsError as exc:
            raise AppendOnlyError(rid) from exc
        try:
            ids = self.run_ids()
            prev = ids[-1] if ids else None
            if dest.exists() or (prev is not None and rid <= prev):
                raise AppendOnlyError(rid)
            targets: dict[str, Record] = (
                {r.record_id: r for t in (Price, IndexValue) for r in self.read(t, corrected=False)}
                if bundle.corrections
                else {}
            )
            files = {}
            for kind, key in FILES.items():
                path = stage / (key + ".jsonl")
                rows = getattr(bundle, key)
                with path.open("xb") as stream:
                    for n, row in enumerate(rows, 1):
                        assigned = replace(
                            row, run_id=rid, record_id=f"{PREFIX[kind]}-{rid}-{n:05}"
                        )
                        checked = kind.from_json(assigned.to_json())
                        if self.registry is not None and isinstance(checked, (IndexValue, Price)):
                            self.registry.validate_observation(checked)
                        if isinstance(checked, Correction):
                            check_target(checked, targets)
                        stream.write(line(checked.to_json()))
                files[path.name] = FileInfo(sha256=digest(path), rows=len(rows))
            manifest = Manifest(
                schema_version=1,
                run_id=rid,
                run_kind=bundle.run_kind,
                started_at=bundle.started_at,
                finished_at=bundle.finished_at,
                code_commit=bundle.code_commit,
                prev_run_id=prev,
                prev_manifest_sha256=digest(self._path(prev) / "manifest.json") if prev else None,
                files=files,
            )
            (stage / "manifest.json").write_bytes(
                line(Manifest.from_json(manifest.to_json()).to_json())
            )
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.rename(stage, dest)
        finally:
            if stage.exists():
                shutil.rmtree(stage)
        return dest

    def read[R: Record](self, record_type: type[R], *, corrected: bool = True) -> Iterator[R]:
        edits = (
            {r.target_record_id: r for r in self.read(Correction, corrected=False)}
            if corrected and record_type in (Price, IndexValue)
            else {}
        )
        for rid in self.run_ids():
            with (self._path(rid) / (FILES[record_type] + ".jsonl")).open(
                encoding="utf8"
            ) as stream:
                for raw in stream:
                    row = record_type.from_json(json.loads(raw))
                    if edit := edits.get(row.record_id):
                        result = edit.apply(row)
                        if isinstance(result, record_type):
                            yield result
                    else:
                        yield row

    def verify(self) -> list[Violation]:
        errors: list[Violation] = []
        seen: dict[str, Record] = {}
        prev = None
        previous_hash = None
        for year in sorted(self.root.glob("*")):
            if not year.is_dir() or year.is_symlink():
                errors.append(Violation(str(year), "unlisted file"))
                continue
            for folder in sorted(year.iterdir()):

                def report(message: str, path: Path = folder) -> None:
                    errors.append(Violation(str(path), message))

                if not folder.is_dir() or folder.is_symlink():
                    report("unlisted file")
                    continue
                rid = folder.name
                if rid[:4] != year.name:
                    report("run_id year mismatch")
                path = folder / "manifest.json"
                files: dict[str, FileInfo] = {}
                try:
                    manifest = Manifest.from_json(json.loads(path.read_bytes()))
                    if manifest.run_id != rid:
                        report("manifest run_id mismatch")
                    if (manifest.prev_run_id, manifest.prev_manifest_sha256) != (
                        prev,
                        previous_hash,
                    ):
                        report("broken chain")
                    files = manifest.files
                    if set(files) != {k + ".jsonl" for k in FILES.values()}:
                        report("manifest files mismatch")
                except (OSError, ValueError) as exc:
                    report(f"missing manifest or schema error: {exc}", path)
                prev = rid
                previous_hash = digest(path) if path.is_file() else None
                for extra in folder.iterdir():
                    if extra.is_symlink() or (
                        extra.name != "manifest.json" and extra.name not in files
                    ):
                        report("unlisted file", extra)
                for kind, key in FILES.items():
                    path = folder / (key + ".jsonl")
                    try:
                        raw = path.read_bytes()
                    except OSError as exc:
                        report(f"missing file: {exc}", path)
                        continue
                    lines = raw.splitlines()
                    info = files.get(path.name)
                    if info and hashlib.sha256(raw).hexdigest() != info.sha256:
                        report("hash mismatch", path)
                    if info and len(lines) != info.rows:
                        report("row count mismatch", path)
                    for n, entry in enumerate(lines, 1):
                        try:
                            row = kind.from_json(json.loads(entry))
                            if row.record_id in seen:
                                report("duplicate record_id", path)
                            seen[row.record_id] = row
                            if row.run_id != rid or row.record_id != f"{PREFIX[kind]}-{rid}-{n:05}":
                                report("run_id or record_id mismatch", path)
                            if isinstance(row, Correction):
                                check_target(row, seen)
                        except (ValueError, ArithmeticError) as exc:
                            report(f"schema error line {n}: {exc}", path)
        return errors
