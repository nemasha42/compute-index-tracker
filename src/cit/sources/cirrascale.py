from __future__ import annotations

import re
from collections.abc import Sequence

from bs4 import BeautifulSoup

from ..http import Page
from ..registry import Registry, Source
from . import ParseResult
from . import fetch_all as fetch

__all__ = ["PARSER_VERSION", "fetch", "parse"]

PARSER_VERSION = "1"


def parse(pages: Sequence[Page], cfg: Source, reg: Registry) -> ParseResult:
    page = pages[0]
    out = ParseResult(parser_version=PARSER_VERSION)
    for feature in BeautifulSoup(page.body, "html.parser").select(".cro-table_feature"):
        model = feature.get_text(strip=True)
        cell = feature.parent and feature.parent.select_one("[data-pricing]")
        if not cell or "Contact" in cell.text:
            out.ignored += 1
            continue
        match = re.fullmatch(r"As low as (.+)/GPUhr", cell.get_text(strip=True))
        if not match:
            out.skipped.append("missing floor")
            continue
        out.price(
            cfg,
            reg,
            page,
            model,
            match[1],
            service="vm",
            stat="min",
            plan="unknown",
            label=cell.get_text(strip=True),
        )
    return out
