"""Live marketplace APIs that need no account: CLORE and Akash.

Vast.ai and RunPod are deliberately not called: their terms forbid automated access.
"""

from __future__ import annotations

import json
import re
from typing import Any

from ..context import Context
from ..model import Row, aggregate, count_text, gpu_model, number
from .util import day_of, snapshot_stamp

CLORE_URL = "https://api.clore.ai/v1/marketplace"
AKASH_URL = "https://console-api.akash.network/v1/gpu-prices"
_CLORE_GPU = re.compile(r"^(\d+)x (.+)$")


def parse_clore(data: dict[str, Any], day: str, retrieved: str) -> list[Row]:
    """CLORE quotes USD per server per day. available=1 marks an unrented server."""
    rows: list[Row] = []
    for server in data.get("servers", []):
        specs = server.get("specs") or {}
        match = _CLORE_GPU.match(str(specs.get("gpu") or ""))
        if match is None:
            continue
        count = int(match.group(1))
        model = gpu_model(match.group(2), number(specs.get("gpuram")))
        usd = (server.get("price") or {}).get("usd") or {}
        country = str((specs.get("net") or {}).get("cc") or "")
        for field, term in (("on_demand_usd", "on_demand"), ("spot", "spot")):
            price = number(usd.get(field))
            if model is not None and count > 0 and price is not None:
                rows.append(Row(day, "clore", model, str(count), country, term,
                                price / 24 / count, "0" if server.get("rented") else "1",
                                "clore_api", retrieved))
    return rows


def parse_akash(data: dict[str, Any], day: str, retrieved: str) -> list[Row]:
    """available is the number of free GPUs of that model on the network."""
    rows: list[Row] = []
    for item in data.get("models", []):
        name = f"{item.get('model', '')} {item.get('ram', '')} {item.get('interface', '')}"
        model = gpu_model(name.replace("Gi", "GB"))
        price = number((item.get("price") or {}).get("med"))
        if model is None or price is None:
            continue
        free = (item.get("availability") or {}).get("available")
        rows.append(Row(day, "akash", model, "", "", "on_demand", price,
                        count_text(free) or ("0" if free == 0 else ""), "akash_api", retrieved))
    return rows


def collect_clore(ctx: Context) -> list[Row]:
    path, retrieved = ctx.fetch.save(CLORE_URL, ctx.dir("clore_api") / f"{snapshot_stamp()}.json")
    data = json.loads(path.read_text())
    return aggregate(parse_clore(data, day_of(retrieved), retrieved), "median")


def collect_akash(ctx: Context) -> list[Row]:
    path, retrieved = ctx.fetch.save(AKASH_URL, ctx.dir("akash_api") / f"{snapshot_stamp()}.json")
    data = json.loads(path.read_text())
    return aggregate(parse_akash(data, day_of(retrieved), retrieved), "median")
