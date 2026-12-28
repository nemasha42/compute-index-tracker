from __future__ import annotations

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
    for row in BeautifulSoup(page.body, "html.parser").select("li"):
        name = row.find("span")
        if not name or not name.text.lower().startswith("nvidia "):
            continue
        number = row.select_one(".sr-only")
        if not number or "$" not in row.text:
            out.skipped.append("missing per-second amount")
            continue
        out.price(
            cfg,
            reg,
            page,
            name.text,
            "$" + number.text,
            service="serverless_gpu",
            unit="gpu_second",
            plan="unknown",
            label="per second",
        )
    return out
