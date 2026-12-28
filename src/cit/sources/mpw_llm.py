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
    for row in records(data, "levels"):
        points.append((cfg.id, row.get("date", ""), row.get("value", "")))
    return levels(pages, cfg, reg, points, out)
