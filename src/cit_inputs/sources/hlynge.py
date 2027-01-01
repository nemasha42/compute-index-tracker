"""hlynge/compute-gpu-data: daily Vast.ai offer and RunPod price snapshots (CC BY 4.0).

https://github.com/hlynge/compute-gpu-data . Read from the published files, not the
marketplaces themselves.
"""

from __future__ import annotations

from typing import Any

import pyarrow as pa  # type: ignore[import-untyped]
import pyarrow.parquet as pq  # type: ignore[import-untyped]

from ..context import Context
from ..model import Row, aggregate, count_text, gpu_model, number
from ..net import GitRepo
from .util import day_of

NAME = "hlynge"
REPO = "https://github.com/hlynge/compute-gpu-data.git"


def parse_vast(records: list[dict[str, Any]], retrieved: str) -> list[Row]:
    """One row per offer; available=1 so the aggregate counts offers."""
    rows: list[Row] = []
    for rec in records:
        model = gpu_model(str(rec.get("gpu_name") or ""), number(rec.get("gpu_ram_gb")))
        price = number(rec.get("price_per_gpu_hr"))
        if model is not None and price is not None:
            rows.append(Row(day_of(rec["snapshot_utc"]), "vast.ai", model,
                            count_text(rec.get("num_gpus")), str(rec.get("country") or ""),
                            "on_demand", price, "1", NAME, retrieved))
    return rows


def parse_runpod(records: list[dict[str, Any]], retrieved: str) -> list[Row]:
    rows: list[Row] = []
    columns = (("secure_price", "on_demand"), ("community_price", "on_demand_community"),
               ("secure_spot_price", "spot"), ("community_spot_price", "spot_community"))
    for rec in records:
        model = gpu_model(str(rec.get("gpu_name") or ""), number(rec.get("gpu_ram_gb")))
        if model is None:
            continue
        for column, term in columns:
            price = number(rec.get(column))
            if price is not None:
                rows.append(Row(day_of(rec["snapshot_utc"]), "runpod", model, "", "", term,
                                price, "", NAME, retrieved))
    return rows


def collect(ctx: Context) -> list[Row]:
    repo = GitRepo(REPO, ctx.dir(NAME) / "repo")
    repo.sync()
    retrieved = repo.fetched_at()
    rows: list[Row] = []
    for prefix, parser in (("data/raw/vastai", parse_vast), ("data/raw/runpod", parse_runpod)):
        for path, blob in repo.files("origin/HEAD", prefix).items():
            if path.endswith(".parquet"):
                records = pq.read_table(pa.BufferReader(repo.blob(blob))).to_pylist()
                rows += aggregate(parser(records, retrieved), "median")
    return rows
