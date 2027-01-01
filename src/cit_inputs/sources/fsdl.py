"""Full Stack Deep Learning 'cloud GPUs' table: every committed version of the CSV.

https://github.com/the-full-stack/website/blob/main/docs/cloud-gpus/cloud-gpus.csv
A value is dated by its commit, so it is 'as listed on that day or earlier'.
"""

from __future__ import annotations

from ..context import Context
from ..model import Row, aggregate, count_text, gpu_model, number, provider_name
from ..net import GitRepo
from .util import csv_records

NAME = "fsdl"
REPO = "https://github.com/the-full-stack/website.git"
FILE = "docs/cloud-gpus/cloud-gpus.csv"


def parse(text: str, day: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for rec in csv_records(text):
        model = gpu_model(rec.get("GPU Type") or "")
        cloud = (rec.get("Cloud") or "").strip()
        count = number(rec.get("GPUs"))
        if model is None or not cloud or count is None:
            continue
        total = number(rec.get("On-demand"))
        per_gpu = number(rec.get("Per-GPU"))
        if per_gpu is None and total is not None:
            per_gpu = total / count
        spot = number(rec.get("Spot"))
        for term, price in (("on_demand", per_gpu),
                            ("spot", spot / count if spot is not None else None)):
            if price is not None:
                rows.append(Row(day, provider_name(cloud), model, count_text(count), "", term,
                                price, "", NAME, retrieved))
    return rows


def collect(ctx: Context) -> list[Row]:
    repo = GitRepo(REPO, ctx.dir(NAME) / "repo")
    repo.sync()
    retrieved = repo.fetched_at()
    rows: list[Row] = []
    for day, commit in repo.daily_commits(ctx.since, (FILE,)):
        rows += aggregate(parse(repo.show(f"{commit}:{FILE}"), day, retrieved), "min")
    return rows
