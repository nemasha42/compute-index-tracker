from __future__ import annotations

import hashlib
import os
import re
import tomllib
import unicodedata
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from io import BytesIO
from pathlib import Path
from typing import Literal, get_type_hints

import pypdf
from bs4 import BeautifulSoup
from bs4.element import Comment, NavigableString, Tag

from .http import HttpError, Page, PoliteClient
from .models import Document, DocumentChange, Model, Section, SectionChange, decode
from .registry import ConfigError, Registry, Source

EXTRACTOR_VERSION = "1-" + pypdf.__version__
TERMS = (
    "median",
    "mean",
    "average",
    "weighted",
    "weight",
    "volume",
    "trimmed",
    "outlier",
    "percentile",
    "exclude",
    "transaction",
    "list price",
    "quote",
    "survey",
    "on-demand",
    "spot",
    "reserved",
    "region",
    "provider",
    "H100",
    "H200",
    "B200",
    "restate",
    "revision",
    "settlement",
    "discretion",
    "prohibited",
    "scrape",
    "automated",
    "redistribute",
)


@dataclass(kw_only=True, frozen=True)
class DocumentConfig(Model):
    id: str
    kind: Literal["methodology", "terms", "contract_spec"]
    url: str
    format: Literal["html", "pdf", "markdown"]
    terms_status: Literal["permits", "silent", "prohibits", "unreviewed"]
    terms_checked_on: date
    terms_note: str = ""
    source_id: str | None = None
    index_id: str | None = None
    selector: str = "main"
    archive_url: str | None = None
    enabled: bool = True

    def owner(self, reg: Registry) -> Source | None:
        key = self.source_id if self.source_id else reg.indices[self.index_id or ""].source_id
        return reg.sources.get(key or "")


def load_documents(path: Path, reg: Registry) -> dict[str, DocumentConfig]:
    data = tomllib.loads(path.read_text())
    if set(data) - {"document"}:
        raise ConfigError("document tables")
    result = {}
    hints = get_type_hints(DocumentConfig)
    for item in data.get("document", []):
        try:
            cfg = DocumentConfig(**{k: decode(hints[k], v, k) for k, v in item.items()})
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ConfigError("document fields") from exc
        if (
            not re.fullmatch("[a-z0-9_-]+", cfg.id)
            or cfg.id in result
            or bool(cfg.index_id) == bool(cfg.source_id)
            or cfg.source_id
            and cfg.source_id not in reg.sources
            or cfg.index_id
            and cfg.index_id not in reg.indices
        ):
            raise ConfigError(cfg.id)
        result[cfg.id] = cfg
    return result


def normalise(text: str) -> str:
    return " ".join(
        re.sub("[\u200b-\u200f\u2060\ufeff]", "", unicodedata.normalize("NFKC", text)).split()
    )


def html_sections(body: bytes, selector: str) -> list[tuple[str, str]]:
    soup = BeautifulSoup(body, "html.parser")
    for node in soup.select("script,style,nav,footer,noscript"):
        node.decompose()
    root = soup.select_one(selector) or soup.body or soup
    heading = "(start)"
    parts: list[str] = []
    result = []
    for child in root.descendants:
        if isinstance(child, Tag) and child.name in ("h1", "h2", "h3", "h4"):
            if parts or heading != "(start)":
                result.append((heading, " ".join(parts)))
            heading = normalise(child.get_text(" ", strip=True))[:80]
            parts = []
        elif (
            isinstance(child, NavigableString)
            and not isinstance(child, Comment)
            and not child.find_parent(["h1", "h2", "h3", "h4"])
            and child.strip()
        ):
            parts.append(str(child))
    if parts or heading != "(start)":
        result.append((heading, " ".join(parts)))
    return result


def markdown_sections(body: bytes) -> list[tuple[str, str]]:
    groups: list[tuple[str, list[str]]] = [("(start)", [])]
    for line in body.decode("utf-8-sig").splitlines():
        if title := re.match(r"\s{0,3}#{1,4}\s+(.*)", line):
            groups.append((normalise(title[1].strip(" #*_"))[:80], []))
        else:
            groups[-1][1].append(line)
    return [(h, "\n".join(lines)) for h, lines in groups if h != "(start)" or "".join(lines).strip()]


# A page that is only a banner or an application shell must not stand in for the terms.
TERMS_HEADING = re.compile(r"terms (?:and conditions|of (?:service|use)|& conditions)", re.IGNORECASE)
TERMS_MIN_CHARS = 1000
GUARDED = frozenset({"jarvis-terms"})


def substantive(sections: Sequence[Section]) -> bool:
    return sum(s.char_count for s in sections) >= TERMS_MIN_CHARS and any(
        TERMS_HEADING.search(s.heading) for s in sections
    )


def pdf_sections(body: bytes) -> list[tuple[str, str]]:
    pages = [p.extract_text() for p in pypdf.PdfReader(BytesIO(body)).pages]
    groups: list[tuple[str, list[str]]] = [("(start)", [])]
    for page in pages:
        for line in page.splitlines():
            text = normalise(line)
            if re.fullmatch(r"\d+(?:\.\d+)*\.?\s+[A-Z].{0,78}", text):
                groups.append((text[:80], []))
            elif text:
                groups[-1][1].append(text)
    if len(groups) < 3:
        return [(f"Page {n}", s) for n, s in enumerate(pages, 1)]
    return [(h, " ".join(lines)) for h, lines in groups if h != "(start)" or lines]


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def extract(page: Page, cfg: DocumentConfig) -> Document:
    if cfg.format == "pdf":
        raw = pdf_sections(page.body)
    elif cfg.format == "markdown":
        raw = markdown_sections(page.body)
    else:
        raw = html_sections(page.body, cfg.selector)
    sections = []
    combined = []
    for heading, body in raw:
        text = normalise(body)
        counts = {
            k: len(re.findall(r"\b" + re.escape(k) + r"\b", text, re.IGNORECASE)) for k in TERMS
        }
        nums = list(dict.fromkeys(re.findall(r"\$?\d[\d,]*(?:\.\d+)?%?", text)))[:100]
        sections.append(
            Section(
                heading=heading,
                text_sha256=digest(text),
                char_count=len(text),
                numbers=nums,
                terms={k: v for k, v in counts.items() if v},
            )
        )
        combined.append(heading + "\n" + text)
    if cfg.id in GUARDED and not substantive(sections):
        raise ValueError("missing substantive terms")
    if not any(s.char_count for s in sections):
        raise ValueError("no document text")
    return Document(
        doc_id=cfg.id,
        doc_kind=cfg.kind,
        url=page.final_url,
        retrieved_at=page.retrieved_at,
        http_status=200,
        content_type=page.content_type,
        byte_length=len(page.body),
        raw_sha256=page.sha256,
        text_sha256=digest("\n\n".join(combined)),
        extractor_version=EXTRACTOR_VERSION,
        same_as=None,
        sections=sections,
    )


def snapshot(client: PoliteClient, cfg: DocumentConfig) -> Document:
    try:
        return extract(client.get(cfg.url), cfg)
    except HttpError as exc:
        if exc.status not in (404, 410):
            raise
        return Document(
            doc_id=cfg.id,
            doc_kind=cfg.kind,
            url=cfg.url,
            retrieved_at=datetime.now(UTC),
            http_status=exc.status,
            content_type=None,
            byte_length=None,
            raw_sha256=None,
            text_sha256=None,
            extractor_version=None,
            same_as=None,
            sections=[],
        )


def keyed(sections: Sequence[Section]) -> dict[tuple[str, int], Section]:
    count: Counter[str] = Counter()
    result = {}
    for section in sections:
        name = section.heading.casefold()
        count[name] += 1
        result[name, count[name]] = section
    return result


def delta(op: str, old: Section | None, new: Section | None) -> SectionChange:
    before = old.numbers if old else []
    after = new.numbers if new else []
    diff = {
        k: (new.terms.get(k, 0) if new else 0) - (old.terms.get(k, 0) if old else 0) for k in TERMS
    }
    return SectionChange(
        op=op,
        heading=new.heading if new else old.heading if old else "(order)",
        old_sha256=old.text_sha256 if old else None,
        new_sha256=new.text_sha256 if new else None,
        old_chars=old.char_count if old else None,
        new_chars=new.char_count if new else None,
        numbers_removed=[n for n in before if n not in after],
        numbers_added=[n for n in after if n not in before],
        terms_delta={k: v for k, v in diff.items() if v},
    )


def compare_sections(before: Sequence[Section], after: Sequence[Section]) -> list[SectionChange]:
    old, new = keyed(before), keyed(after)
    result = []
    matched = {key: key for key in old if key in new}
    for key, s in old.items():
        if key in matched:
            if s.text_sha256 != new[key].text_sha256:
                result.append(delta("changed", s, new[key]))
            continue
        rename = next(
            (
                k
                for k, t in new.items()
                if k not in old and k not in matched.values() and t.text_sha256 == s.text_sha256
            ),
            None,
        )
        if rename is not None:
            matched[key] = rename
            result.append(delta("renamed", s, new[rename]))
        else:
            result.append(delta("removed", s, None))
    reverse = set(matched.values())
    for key, t in new.items():
        if key not in reverse:
            result.append(delta("added", None, t))
    if [matched[k] for k in old if k in matched] != [k for k in new if k in reverse]:
        result.append(delta("moved", None, None))
    return result


def describe(change: SectionChange) -> str:
    items = [f"{change.heading} {change.op}"]
    if change.numbers_removed:
        items.append("removed " + ", ".join(change.numbers_removed))
    if change.numbers_added:
        items.append("added " + ", ".join(change.numbers_added))
    items.extend(f"{key} {n:+d}" for key, n in change.terms_delta.items())
    items.append(f"{change.old_chars or 0} to {change.new_chars or 0} characters")
    return ", ".join(items)


def valid_snapshot(doc: Document) -> bool:
    """False for an old snapshot that today's extraction would refuse."""
    return doc.doc_id not in GUARDED or doc.sections is None or substantive(doc.sections)


def compare(
    current: Document, history: Sequence[Document]
) -> tuple[Document, list[DocumentChange]]:
    refused = {d.record_id for d in history if not valid_snapshot(d)}
    prior = [
        d
        for d in history
        if d.doc_id == current.doc_id and d.record_id not in refused and d.same_as not in refused
    ]
    last = prior[-1] if prior else None
    old = next((d for d in reversed(prior) if d.text_sha256), None)
    changes: list[DocumentChange] = []

    def log(
        kind: Literal["first_seen", "changed", "unavailable", "available_again", "rebaselined"],
        message: str,
        details: list[SectionChange] | None = None,
    ) -> None:
        previous = last if kind in ("unavailable", "available_again") else old
        changes.append(
            DocumentChange(
                doc_id=current.doc_id,
                change_type=kind,
                previous_record_id=previous.record_id if previous else None,
                new_record_id=current.record_id,
                sections=details or [],
                summary=message,
            )
        )

    if current.text_sha256 is None:
        if last and last.text_sha256:
            log("unavailable", "document unavailable")
    elif not old:
        log("first_seen", "first snapshot")
    else:
        if last and last.text_sha256 is None:
            log("available_again", "document available again")
        if old.extractor_version != current.extractor_version:
            log(
                "rebaselined",
                "our reader changed, document identical"
                if old.raw_sha256 == current.raw_sha256
                else "our reader changed; cannot tell if the document changed",
            )
        elif old.text_sha256 == current.text_sha256:
            current = replace(current, same_as=old.same_as or old.record_id, sections=None)
        else:
            baseline = next(d for d in prior if d.record_id == (old.same_as or old.record_id))
            details = compare_sections(baseline.sections or [], current.sections or [])
            log("changed", "; ".join(map(describe, details)) or "heading case changed", details)
    return current, changes


def capture_name(cfg: DocumentConfig) -> str:
    return "original." + ("md" if cfg.format == "markdown" else cfg.format)


def capture(client: PoliteClient, cfg: DocumentConfig, root: Path = Path("methodology")) -> Path:
    if "CI" in os.environ:
        raise RuntimeError("CI capture refused")
    page = client.get(cfg.url)
    extract(page, cfg)
    path = (
        root
        / (cfg.index_id or cfg.id)
        / page.retrieved_at.date().isoformat()
        / capture_name(cfg)
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(page.body)
    return path
