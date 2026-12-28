from __future__ import annotations

import json
from collections.abc import Sequence

from ..http import Page
from ..registry import Registry, Source
from . import ParseResult, levels, records
from . import fetch_all as fetch

__all__ = ["PARSER_VERSION", "fetch", "parse"]

PARSER_VERSION = "1"


def parse(pages: Sequence[Page], cfg: Source, reg: Registry) -> ParseResult:
    page = pages[0]
    out = ParseResult(parser_version=PARSER_VERSION)
    points = []
    data = json.loads(page.body, parse_float=str, parse_int=str)
    for row in records(data, "series"):
        for field in ("frontier", "mid", "budget"):
            if field in row and row[field] is None:
                out.ignored += 1
                continue
            ident = cfg.id + "-" + field
            points.append((ident, row.get("month", ""), row.get(field, "")))
    return levels(pages, cfg, reg, points, out)
