"""toolshedlabs-hash/gpu-price-feed: cheapest price per provider and GPU on each run."""

from __future__ import annotations

import json
import logging

from ..context import Context
from ..model import Row, aggregate, gpu_model, number, provider_name
from ..net import GitRepo
from .util import day_of

log = logging.getLogger(__name__)

NAME = "toolshed"
REPO = "https://github.com/toolshedlabs-hash/gpu-price-feed.git"


def parse(text: str, retrieved: str) -> list[Row]:
    rows: list[Row] = []
    for line in text.splitlines():
        try:
            run = json.loads(line)
        except json.JSONDecodeError as error:
            log.warning("toolshed: unreadable line skipped: %s", error)
            continue
        day = day_of(run.get("collected_at", ""))
        for provider, gpus in run.get("cheapest", {}).items():
            for name, value in gpus.items():
                model, price = gpu_model(name), number(value)
                if model is not None and price is not None:
                    rows.append(Row(day, provider_name(provider), model, "", "", "on_demand",
                                    price, "", NAME, retrieved))
    return rows


def collect(ctx: Context) -> list[Row]:
    repo = GitRepo(REPO, ctx.dir(NAME) / "repo")
    repo.sync()
    retrieved = repo.fetched_at()
    rows: list[Row] = []
    for path in repo.files("origin/HEAD", "data/history/v2"):
        if path.endswith(".jsonl"):
            rows += parse(repo.show(f"origin/HEAD:{path}"), retrieved)
    return aggregate(rows, "min")
