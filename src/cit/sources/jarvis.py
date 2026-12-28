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
    for row in BeautifulSoup(page.body, "html.parser").select("div.grid:has(h3)"):
        cells = row.find_all(recursive=False)
        if not cells or not cells[0].find("h3", recursive=False):
            continue
        model = cells[0].get_text(strip=True)
        if "vCPU" in model:
            out.ignored += 1
            continue
        if len(cells) != 6:
            out.skipped.append("missing columns")
            continue
        for plan, cell in zip(("on_demand", "spot"), cells[4:], strict=True):
            text = next((x for x in cell.stripped_strings if "%" not in x), "")
            if not any(symbol in text for symbol in ("$", "€", "£")):
                out.skipped.append(f"no {plan} price shown: {model[:40]!r} shows {text[:30]!r}")
                continue
            out.price(
                cfg,
                reg,
                page,
                model,
                text,
                service="vm",
                plan=plan,
                shape=" | ".join(cell.get_text(" ",strip=True) for cell in cells[1:4]),
                label="On-demand / hr" if plan == "on_demand" else "Spot / hr",
            )
    return out
