"""Azure Retail Prices API: current list prices by region, including reservations.

https://prices.azure.com/api/retail/prices (public, no account).
"""

from __future__ import annotations

import json
import logging
from typing import Any
from urllib.parse import quote

from ..context import Context
from ..model import Row, aggregate, number
from .util import day_of, snapshot_stamp

log = logging.getLogger(__name__)

NAME = "azure_retail"
BASE = "https://prices.azure.com/api/retail/prices?api-version=2023-01-01-preview&%24filter="
SKUS: dict[str, tuple[str, int]] = {
    "Standard_NC24ads_A100_v4": ("A100-80GB-PCIE", 1),
    "Standard_NC48ads_A100_v4": ("A100-80GB-PCIE", 2),
    "Standard_NC96ads_A100_v4": ("A100-80GB-PCIE", 4),
    "Standard_ND96asr_v4": ("A100-40GB-SXM", 8),
    "Standard_ND96amsr_A100_v4": ("A100-80GB-SXM", 8),
    "Standard_NC40ads_H100_v5": ("H100-NVL", 1),
    "Standard_NC80adis_H100_v5": ("H100-NVL", 2),
    "Standard_ND96isr_H100_v5": ("H100-SXM", 8),
    "Standard_ND96isr_H200_v5": ("H200-SXM", 8),
}


def parse(items: list[dict[str, Any]], day: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for item in items:
        sku = SKUS.get(str(item.get("armSkuName")))
        if (sku is None or "Windows" in str(item.get("productName"))
                or "Low Priority" in str(item.get("skuName"))
                or item.get("currencyCode") != "USD"):
            continue
        model, gpus = sku
        region = str(item.get("armRegionName") or "")

        found: list[tuple[str, float | None]] = []
        price = number(item.get("retailPrice"))
        kind = item.get("type")
        if kind == "Consumption":
            found.append(("spot" if "Spot" in str(item.get("skuName")) else "on_demand", price))
            for plan in item.get("savingsPlan") or []:
                years = str(plan.get("term", "")).split(" ")[0]
                found.append((f"savings_plan_{years}y", number(plan.get("retailPrice"))))
        elif kind == "Reservation" and price is not None:
            # A reservation's retailPrice is the total for the whole term.
            years = str(item.get("reservationTerm", "")).split(" ")[0]
            if years.isdigit():
                found.append((f"reserved_{years}y", price / (8760 * int(years))))
        rows += [Row(day, "azure", model, str(gpus), region, term, value / gpus, "", NAME,
                     retrieved) for term, value in found if value is not None]
    return rows


def collect(ctx: Context) -> list[Row]:
    stamp = snapshot_stamp()
    rows: list[Row] = []
    for sku in SKUS:
        url: str | None = BASE + quote(f"armSkuName eq '{sku}'")
        page = 0
        while url:
            path, retrieved = ctx.fetch.save(url, ctx.dir(NAME) / f"{stamp}_{sku}_{page}.json")
            data = json.loads(path.read_text())
            rows += parse(data["Items"], day_of(retrieved), retrieved)
            url = data.get("NextPageLink")
            page += 1
    return aggregate(rows, "min")
