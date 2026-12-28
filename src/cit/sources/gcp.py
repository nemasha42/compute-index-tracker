from __future__ import annotations

import re
from collections.abc import Sequence

from bs4 import BeautifulSoup

from ..http import Page
from ..normalise import commitment
from ..registry import Registry, Source
from . import ParseResult
from . import fetch_all as fetch

__all__ = ["PARSER_VERSION", "fetch", "parse"]

PARSER_VERSION = "1"


def parse(pages: Sequence[Page], cfg: Source, reg: Registry) -> ParseResult:
    page = pages[0]
    out = ParseResult(parser_version=PARSER_VERSION)
    for table in BeautifulSoup(page.body, "html.parser").select("table"):
        if not table.tr:
            continue
        headers = [t.get_text(strip=True) for t in table.tr.select("th,td")]
        if headers[:3] != ["Machine type", "GPU", "Components"]:
            continue
        for row in table.select("tr")[1:]:
            cells = [t.get_text(" ", strip=True) for t in row.select("td")]
            if len(cells) < 3 or not cells[1]:
                continue
            count = re.search(r"GPUs:\s*(\d+)(?![\d/])", cells[2])
            if "/" in cells[2].partition("vCPU")[0]:
                out.ignored += 1
                continue
            if not count or len(cells) != len(headers):
                out.skipped.append("missing GPU count or column")
                continue
            try:
                gpus = int(count[1])
            except ValueError as exc:
                out.skipped.append(type(exc).__name__)
                continue
            if not gpus:
                out.skipped.append("invalid GPU count")
                continue
            for header, price in zip(headers[3:], cells[3:], strict=True):
                if price.endswith("-spot"):
                    continue
                if price in ("N/A", "-", "—"):
                    continue
                if header.startswith("Price (USD)"):
                    plan, months = "on_demand", None
                elif "Spot pricing" in header:
                    plan, months = "spot", None
                elif header.startswith("Compute Resource CUDs"):
                    plan, months = commitment(header)
                else:
                    out.ignored += 1
                    continue
                match = re.fullmatch(r"(\$[\d., ]+)\s*/\s*1 hour", price)
                if not match:
                    out.skipped.append("missing hourly rate")
                    continue
                text = match[1].rstrip()
                out.price(
                    cfg,
                    reg,
                    page,
                    cells[1],
                    text,
                    service="vm",
                    amount=text.replace(" ", ""),
                    unit="instance_hour",
                    count=gpus,
                    shape=cells[0]+" | "+cells[2],
                    plan=plan,
                    months=months,
                    label=header.split("info")[0],
                )
    return out
