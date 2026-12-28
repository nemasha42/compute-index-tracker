from __future__ import annotations

import json
import re
from collections.abc import Sequence

from ..http import Page
from ..registry import Registry, Source
from . import ParseResult, records
from . import fetch_all as fetch

__all__ = ["PARSER_VERSION", "fetch", "parse"]

PARSER_VERSION = "1"


def parse(pages: Sequence[Page], cfg: Source, reg: Registry) -> ParseResult:
    page = pages[0]
    out = ParseResult(parser_version=PARSER_VERSION)
    data = json.loads(page.body, parse_float=str, parse_int=str)
    for server in records(data, "servers"):
        try:
            match = re.fullmatch(r"(\d+)x\s+(.+)", server["specs"]["gpu"])
            if not match or len(match[1]) > 3:
                raise ValueError("gpu")
            count = int(match[1])
            if count < 1:
                raise ValueError("count")
            rates = server["price"]["usd"]
            for key, plan in (("on_demand_usd", "on_demand"), ("spot_usd", "spot")):
                if key not in rates and plan == "spot":
                    continue
                text = rates.get(key)
                if key in rates and text is None:
                    out.ignored += 1
                    continue
                if not isinstance(text, str):
                    out.skipped.append("missing USD amount")
                    continue
                if plan == "spot" and re.fullmatch(r"0(?:\.0+)?", text):
                    out.ignored += 1
                    continue
                out.price(
                    cfg,
                    reg,
                    page,
                    match[2],
                    text,
                    service="marketplace_offer",
                    amount="$" + text,
                    unit="instance_unknown",
                    count=count,
                    plan=plan,
                    label=key,
                    available=not server["rented"]
                    if isinstance(server.get("rented"), bool)
                    else None,
                )
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            out.skipped.append("invalid offer: " + type(exc).__name__)
    return out
