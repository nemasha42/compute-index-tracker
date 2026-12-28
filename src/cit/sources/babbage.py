from __future__ import annotations

import re
from collections.abc import Sequence
from datetime import date

from bs4 import BeautifulSoup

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
    text = BeautifulSoup(page.body, "html.parser").get_text(" ", strip=True)
    for stamp, value in re.findall(r"Latest \(([^)]+)\): BI-G ([^ ]+)", text):
        try:
            day = date.fromisoformat(stamp)
        except ValueError as exc:
            out.skipped.append(type(exc).__name__)
            continue
        if day > date(2026, 12, 31):
            out.skipped.append("outside licence window")
            continue
        points.append((cfg.id, stamp, value))
    return levels(pages, cfg, reg, points, out)
