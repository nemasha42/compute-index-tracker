"""Copies of what is rented now: the 500.farm Vast.ai exporter and the CLORE marketplace.

Neither publishes history, so the raw snapshot is the record; no price rows are returned.
"""

from __future__ import annotations

from ..context import Context
from ..model import Row
from .markets import CLORE_URL
from .util import snapshot_stamp

VAST_URL = "https://500.farm/vastai-exporter/gpu-stats"


def collect_vast_rented(ctx: Context) -> list[Row]:
    """Rented and available counts with price percentiles per GPU model."""
    ctx.fetch.save(VAST_URL, ctx.dir("vast_500farm") / f"gpu-stats_{snapshot_stamp()}.json")
    return []


def collect_clore_rented(ctx: Context) -> list[Row]:
    """Every listed server with its rented flag, kept apart from the price rows."""
    ctx.fetch.save(CLORE_URL, ctx.dir("clore_snapshots") / f"marketplace_{snapshot_stamp()}.json")
    return []
