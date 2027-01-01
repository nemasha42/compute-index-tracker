"""AWS public Price List bulk files: on-demand and reserved prices, one version a quarter.

https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/index.json
Region files are large, so only the header and GPU instance lines are kept on disk.
"""

from __future__ import annotations

import json
import logging
import time

import httpx

from ..context import Context
from ..model import Row, aggregate, number
from ..net import FetchError, utc_stamp
from .util import csv_records

log = logging.getLogger(__name__)

NAME = "aws_pricelist"
BASE = "https://pricing.us-east-1.amazonaws.com"
REGIONS = ("us-east-1", "us-west-2")
INSTANCES: dict[str, tuple[str, int]] = {
    "p4d.24xlarge": ("A100-40GB-SXM", 8), "p4de.24xlarge": ("A100-80GB-SXM", 8),
    "p5.4xlarge": ("H100-SXM", 1), "p5.48xlarge": ("H100-SXM", 8),
    "p5e.48xlarge": ("H200-SXM", 8), "p5en.48xlarge": ("H200-SXM", 8),
    "p6-b200.48xlarge": ("B200-SXM", 8), "p6-b300.48xlarge": ("B300-SXM", 8),
}
_OPTIONS = {"No Upfront": "noupfront", "All Upfront": "allupfront",
            "Partial Upfront": "partialupfront"}


def quarterly(versions: dict[str, str], since: str) -> list[tuple[str, str]]:
    """(effective date, version) for the first version of each quarter, plus the latest."""
    ordered = sorted((day, version) for version, day in versions.items() if day >= since)
    first: dict[str, tuple[str, str]] = {}
    for day, version in ordered:
        first.setdefault(f"{day[:4]}-{(int(day[5:7]) - 1) // 3}", (day, version))
    chosen = list(first.values())
    if ordered and ordered[-1] not in chosen:
        chosen.append(ordered[-1])
    return chosen


def wanted(line: str) -> bool:
    return any(f'"{name}"' in line for name in INSTANCES)


def parse(text: str, day: str, region: str, retrieved: str) -> list[Row]:
    """Text is the CSV from its column header onwards."""
    fees: dict[tuple[str, str], float] = {}
    hourly: dict[tuple[str, str], float] = {}
    for rec in csv_records(text):
        if (rec.get("Instance Type") not in INSTANCES or rec.get("Operating System") != "Linux"
                or rec.get("Tenancy") != "Shared" or rec.get("Pre Installed S/W") != "NA"
                or rec.get("CapacityStatus") != "Used"):
            continue
        term_type = rec.get("TermType")
        if term_type == "OnDemand":
            term = "on_demand"
        elif term_type == "Reserved":
            option = _OPTIONS.get(rec.get("PurchaseOption") or "")
            length = (rec.get("LeaseContractLength") or "").replace("yr", "y")
            if option is None or not length:
                continue
            term = f"reserved_{length}_{rec.get('OfferingClass')}_{option}"
        else:
            continue
        key = (str(rec["Instance Type"]), term)
        price = number(rec.get("PricePerUnit"))
        if price is None:
            continue
        if rec.get("Unit") == "Quantity":
            fees[key] = price
        else:
            hourly[key] = price
    rows: list[Row] = []
    for key in sorted(set(fees) | set(hourly)):
        instance, term = key
        model, gpus = INSTANCES[instance]
        total = hourly.get(key, 0.0)
        if key in fees:
            years = 3 if "_3y_" in term else 1
            total += fees[key] / (8760 * years)
        if total > 0:
            rows.append(Row(day, "aws", model, str(gpus), region, term, total / gpus, "",
                            NAME, retrieved))
    return rows


def _download(ctx: Context, url: str) -> str:
    """Stream the CSV, keeping the header and GPU lines only."""
    for attempt in range(3):
        kept: list[str] = []
        try:
            with ctx.fetch.client.stream("GET", url) as response:
                if response.status_code != 200:
                    if response.status_code not in (429, 500, 502, 503, 529):
                        raise FetchError(f"{url}: HTTP {response.status_code}")
                    raise httpx.TransportError(f"HTTP {response.status_code}")
                header = False
                for line in response.iter_lines():
                    if not header:
                        header = line.startswith('"SKU"')
                        if header:
                            kept.append(line)
                    elif wanted(line):
                        kept.append(line)
            return "\n".join(kept) + "\n"
        except httpx.TransportError as error:
            log.warning("aws download failed (%s), attempt %d", error, attempt + 1)
            time.sleep(2**attempt)
    raise FetchError(f"{url}: gave up")


def collect(ctx: Context) -> list[Row]:
    index, _ = ctx.fetch.save(f"{BASE}/offers/v1.0/aws/AmazonEC2/index.json",
                              ctx.dir(NAME) / f"index_{ctx.today()}.json")
    listed = json.loads(index.read_text())["versions"]
    versions = {v: str(m["versionEffectiveBeginDate"])[:10] for v, m in listed.items()}
    rows: list[Row] = []
    for day, version in quarterly(versions, ctx.since):
        for region in REGIONS:
            path = ctx.dir(NAME) / f"{version}_{region}.csv"
            try:
                if not path.exists():
                    url = f"{BASE}/offers/v1.0/aws/AmazonEC2/{version}/{region}/index.csv"
                    path.write_text(_download(ctx, url))
                    log.info("aws %s %s held", day, region)
            except FetchError as error:
                log.warning("aws: %s", error)
                continue
            rows += parse(path.read_text(), day, region, utc_stamp(path.stat().st_mtime))
    return aggregate(rows, "min")
