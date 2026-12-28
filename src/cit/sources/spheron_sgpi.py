from __future__ import annotations

import csv
from collections.abc import Sequence
from io import StringIO

from ..http import Page
from ..registry import Registry, Source
from . import ParseResult, levels
from . import fetch_all as fetch

__all__ = ["PARSER_VERSION", "fetch", "parse"]

PARSER_VERSION = "1"


def parse(pages: Sequence[Page], cfg: Source, reg: Registry) -> ParseResult:
    page = pages[0]
    out = ParseResult(parser_version=PARSER_VERSION)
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
        points.append((ident, row.get("date") or "", row.get("median_usd_per_gpu_hour") or ""))
    return levels(pages, cfg, reg, points, out)
