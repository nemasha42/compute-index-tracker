from __future__ import annotations

import csv
from collections.abc import Sequence
from dataclasses import replace
from io import StringIO

from ..http import Page
from ..models import IndexValue
from ..registry import Registry, Source
from . import ParseResult, levels
from . import fetch_all as fetch

__all__ = ["PARSER_VERSION", "fetch", "parse"]

PARSER_VERSION = "1"


def parse(pages: Sequence[Page], cfg: Source, reg: Registry) -> ParseResult:
    page = pages[0]
    out = ParseResult(parser_version=PARSER_VERSION)
    metadata: dict[tuple[str, str | None], tuple[str | None, int | None]] = {}
    points = []
    for row in csv.DictReader(StringIO(page.body.decode("utf-8-sig"))):
        name = (row.get("gpu") or "").lower().replace(" ", "-")
        ident = f"{cfg.id}-{name}-{row.get('tier')}"
        if not name or not row.get("tier"):
            out.skipped.append("missing GPU or tier")
            continue
        if row.get("status") == "none" or ident not in reg.indices:
            out.ignored += 1
            continue
        count = row.get("providers")
        try:
            providers = int(count) if count else None
            if providers is not None and providers < 0:
                raise ValueError("negative count")
        except ValueError as exc:
            out.skipped.append(str(exc))
            continue
        metadata[ident, row.get("date") or ""] = (row.get("status") or None, providers)
        points.append((ident, row.get("date") or "", row.get("median_usd_per_gpu_hour") or ""))
    result = levels(pages, cfg, reg, points, out)
    for i, item in enumerate(result.rows):
        if isinstance(item, IndexValue):
            status, n = metadata[item.index_id, item.as_of_text]
            result.rows[i] = replace(item, quality=status, provider_count=n)
    return result
