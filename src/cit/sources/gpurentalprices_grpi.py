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
        if row.get("series") != "GPU Rental Price Index":
            out.ignored += 1
            continue
        points.append((cfg.id, row.get("month_end_date") or "", row.get("month_end") or ""))
    return levels(pages, cfg, reg, points, out)
