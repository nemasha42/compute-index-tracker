"""Monthly Internet Archive captures of provider price pages.

Each parser reads one known page layout. A capture in another layout yields no rows and
is counted as unread; nothing is guessed.
"""

from __future__ import annotations

import html
import json
import logging
import re
from collections.abc import Callable
from urllib.parse import quote

from ..context import Context
from ..model import Row, aggregate, gpu_model, number
from ..net import FetchError

log = logging.getLogger(__name__)

NAME = "wayback"
Quote = tuple[str, str, str, float]  # model, gpu_count, term, usd per GPU-hour


def page_text(markup: str) -> str:
    """Visible text with every tag boundary as a single '|'."""
    text = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", markup)
    text = html.unescape(re.sub(r"<[^>]+>", "|", text)).replace("\xa0", " ")
    return re.sub(r"\s*\|[\s|]*", "|", text)


def parse_nebius(text: str) -> list[Quote]:
    if not re.search(r"On[- ]demand\|Reserve", text):
        return []
    quotes: list[Quote] = []
    pattern = (r"\|(\d+) ?× ?(H100|H200|B200|B300) SXM\|\d+\|\d+\|\d+\|\$([\d.]+)"
               r"(?:\|\$([\d.]+))?")
    for count, family, on_demand, reserved in re.findall(pattern, text):
        for value, term in ((on_demand, "on_demand"), (reserved, "reserved_from")):
            price = number(value)
            if price is not None:
                quotes.append((f"{family}-SXM", count, term, price / int(count)))
    return quotes


def parse_datacrunch(text: str) -> list[Quote]:
    if "On demand price|6-month price|2-year price" not in text:
        return []
    quotes: list[Quote] = []
    pattern = (r"\|(\d)(?:A100|H100|H200|B200|B300)\.[^|]*\|([^|]+)\|\d+\|(?:[^$]{0,60}?)"
               r"\$([\d.]+)/h\|\$([\d.]+)/h\|\$([\d.]+)/h")
    for count, name, *prices in re.findall(pattern, text):
        model = gpu_model(name)
        if model is None or int(count) == 0:
            continue
        for value, term in zip(prices, ("on_demand", "reserved_6mo", "reserved_2y"),
                               strict=True):
            price = number(value)
            if price is not None:
                quotes.append((model, count, term, price / int(count)))
    return quotes


def parse_fluidstack(text: str) -> list[Quote]:
    pattern = (r"\|((?:H100|H200|B200|B300|A100)(?: 80GB| 40GB)?(?: SXM| PCIe| NVL)?)"
               r"\|\$([\d.]+)\|/ ?GPU ?/ ?[Hh]")
    quotes: list[Quote] = []
    for name, value in re.findall(pattern, text):
        model, price = gpu_model(name), number(value)
        if model is not None and price is not None:
            quotes.append((model, "", "on_demand", price))
    return quotes


def parse_voltagepark(text: str) -> list[Quote]:
    if "H100" not in text:
        return []
    quotes: list[Quote] = []
    pattern = r"\|On-[Dd]emand, ([^|]*?(?:Ethernet|Infiniband))\|\$([\d.]+)/hr"
    for network, value in re.findall(pattern, text):
        price = number(value)
        if price is not None:
            term = "on_demand" if "Ethernet" in network else "on_demand_infiniband"
            quotes.append(("H100-SXM", "", term, price))
    return quotes


PAGES: dict[str, tuple[str, Callable[[str], list[Quote]]]] = {
    "nebius.com/prices": ("nebius", parse_nebius),
    "datacrunch.io/products": ("verda", parse_datacrunch),
    "www.fluidstack.io/pricing": ("fluidstack", parse_fluidstack),
    "www.voltagepark.com/pricing": ("voltagepark", parse_voltagepark),
}


def captures(ctx: Context, page: str) -> list[str]:
    """One capture timestamp per month since ctx.since."""
    url = ("https://web.archive.org/cdx/search/cdx?output=json&fl=timestamp"
           "&filter=statuscode:200&collapse=timestamp:6"
           f"&from={ctx.since[:4]}{ctx.since[5:7]}&url={quote(page, safe='')}")
    path, _ = ctx.fetch.save(url, ctx.dir(NAME) / f"cdx_{page.replace('/', '_')}.json")
    rows = json.loads(path.read_text() or "[]")
    return [r[0] for r in rows[1:]]


def collect(ctx: Context) -> list[Row]:
    rows: list[Row] = []
    for page, (provider, parser) in PAGES.items():
        unread = 0
        try:
            stamps = captures(ctx, page)
        except (FetchError, ValueError) as error:
            log.warning("wayback: no capture list for %s: %s", page, error)
            continue
        for stamp in stamps:
            url = f"https://web.archive.org/web/{stamp}id_/https://{page}"
            try:
                path, retrieved = ctx.fetch.save(
                    url, ctx.dir(NAME) / page.replace("/", "_") / f"{stamp}.html")
            except FetchError as error:
                log.warning("wayback: %s", error)
                continue
            quotes = parser(page_text(path.read_text(errors="replace")))
            unread += not quotes
            day = f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}"
            rows += [Row(day, provider, model, count, "", term, price, "", NAME, retrieved)
                     for model, count, term, price in quotes]
        log.info("wayback %s: %d captures, %d not readable", page, len(stamps), unread)
    return aggregate(rows, "min")
