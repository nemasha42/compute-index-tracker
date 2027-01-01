"""dstack gpuhunt public catalogs: current offers by provider and region.

https://github.com/dstackai/gpuhunt . Only the current version of each catalog is listed.
"""

from __future__ import annotations

import io
import logging
import zipfile

from ..context import Context
from ..model import Row, aggregate, count_text, gpu_model, number, provider_name
from ..net import FetchError
from .util import csv_records

log = logging.getLogger(__name__)

NAME = "gpuhunt"
BASE = "https://dstack-gpu-pricing.s3.eu-west-1.amazonaws.com/v3"
# vastai and runpod are left out: their terms forbid automated collection at the source.
PROVIDERS = ("aws", "azure", "verda", "gcp", "lambdalabs", "nebius", "oci", "cloudrift",
             "crusoe", "daytona", "digitalocean", "hotaisle", "jarvislabs", "lium",
             "massedcompute", "seeweb", "vultr")


def parse(text: str, provider: str, day: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        model = gpu_model(rec.get("gpu_name") or "", number(rec.get("gpu_memory")))
        count, price = number(rec.get("gpu_count")), number(rec.get("price"))
        if model is None or count is None or price is None:
            continue
        term = "spot" if (rec.get("spot") or "").lower() == "true" else "on_demand"
        rows.append(Row(day, provider_name(provider), model, count_text(count),
                        rec.get("location") or "", term, price / count, "", NAME, retrieved))
    return rows


def collect(ctx: Context) -> list[Row]:
    rows: list[Row] = []
    for provider in PROVIDERS:
        try:
            version = ctx.fetch.get(f"{BASE}/{provider}/version").decode().strip()
            path, retrieved = ctx.fetch.save(f"{BASE}/{provider}/{version}/catalog.zip",
                                             ctx.dir(NAME) / f"{provider}_{version}.zip")
            with zipfile.ZipFile(io.BytesIO(path.read_bytes())) as archive:
                text = archive.read(f"{provider}.csv").decode()
        except (FetchError, zipfile.BadZipFile, KeyError, UnicodeDecodeError) as error:
            log.warning("gpuhunt %s: %s", provider, error)
            continue
        day = f"{version[:4]}-{version[4:6]}-{version[6:8]}"
        rows += parse(text, provider, day, retrieved)
    return aggregate(rows, "min")
