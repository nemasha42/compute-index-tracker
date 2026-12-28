from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from .models import Region
from .registry import Registry


class ParseError(ValueError):
    """Unrecognised input."""


class UnknownGpu(ParseError):
    """Model outside the registry."""


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str


def parse_money(text: str) -> Money:
    match = re.fullmatch(
        r"(?:(USD|EUR|GBP|[$€£])\s*([0-9.,]+)|([0-9.,]+)\s*(USD|EUR|GBP|[$€£]))", text.strip()
    )
    if not match:
        raise ParseError("money")
    symbol = match[1] or match[4]
    number = match[2] or match[3]
    if "." not in number and re.search(r",\d{2}$", number):
        number = number[:-3] + "." + number[-2:]
    if not re.fullmatch(r"(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", number):
        raise ParseError("amount")
    try:
        return Money(
            Decimal(number.replace(",", "")),
            {"$": "USD", "€": "EUR", "£": "GBP"}.get(symbol, symbol),
        )
    except InvalidOperation as exc:
        raise ParseError("amount") from exc


def gpu_model(text: str, registry: Registry) -> str:
    matches = []
    for model in registry.gpu_models.values():
        for alias in model.aliases:
            key = re.sub(r"[\s-]", "", alias)
            boundary = r"(?![a-z0-9])" if key[-1].isdigit() else r"(?![a-z])"
            pattern = r"(?<![a-z0-9])" + r"[\s-]*".join(map(re.escape, key)) + boundary
            if re.search(pattern, text, re.IGNORECASE):
                matches.append((len(key), model.id))
    if not matches:
        raise UnknownGpu("model")
    return max(matches)[1]


def region(text: str) -> Region:
    value = text.strip().casefold()
    table: dict[str, Region] = {
        "united states": "us",
        "usa": "us",
        "us": "us",
        "virginia": "us",
        "iowa": "us",
        "oregon": "us",
        "europe": "eu",
        "germany": "eu",
        "france": "eu",
        "netherlands": "eu",
        "frankfurt": "eu",
        "eu": "eu",
        "united kingdom": "uk",
        "london": "uk",
        "uk": "uk",
        "canada": "ca",
        "asia": "apac",
        "asia pacific": "apac",
        "japan": "apac",
        "singapore": "apac",
        "australia": "apac",
        "global": "global",
        "worldwide": "global",
        "brazil": "latam",
        "south africa": "africa",
    }
    prefixes: dict[str, Region] = {
        "us-": "us",
        "europe-west2": "uk",
        "eu-west-2": "uk",
        "eu-": "eu",
        "europe-": "eu",
        "ca-": "ca",
        "northamerica-": "ca",
        "asia-": "apac",
        "ap-": "apac",
        "australia-": "apac",
        "me-": "me",
        "sa-": "latam",
        "af-": "africa",
    }
    for prefix, code in prefixes.items():
        if value.startswith(prefix):
            return code
    return table.get(value, "unknown")


def commitment(text: str) -> tuple[str, int | None]:
    value = text.lower()
    if re.search(r"\b(spot|preemptible)\b", value):
        return "spot", None
    if re.search(r"on[ -]?demand|pay.as.you.go", value):
        return "on_demand", None
    match = re.search(r"\b(\d+)[ -]*(year|yr|month|mo)s?\b", value)
    if match:
        try:
            months = int(match[1]) * (12 if match[2].startswith("y") else 1)
        except ValueError as exc:
            raise ParseError("term") from exc
        if months > 0:
            return "reserved", months
    return "unknown", None
