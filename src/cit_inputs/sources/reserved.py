"""Keep a dated copy of neocloud price pages that show reserved terms (no history is published)."""

from __future__ import annotations

import logging

from ..context import Context
from ..model import Row
from ..net import FetchError
from .util import snapshot_stamp

log = logging.getLogger(__name__)

PAGES: dict[str, str] = {
    "lambda": "https://lambda.ai/pricing",
    "hyperstack": "https://www.hyperstack.cloud/gpu-pricing",
    "nebius": "https://nebius.com/prices",
    "crusoe": "https://www.crusoe.ai/cloud/pricing",
    "together": "https://www.together.ai/pricing",
    "digitalocean": "https://www.digitalocean.com/pricing/gpu-droplets",
    "latitude": "https://www.latitude.sh/pricing",
    "verda_h100": "https://verda.com/h100",
    "verda_h200": "https://verda.com/h200",
    "verda_b200": "https://verda.com/b200",
}


def collect(ctx: Context) -> list[Row]:
    """Save each page; returns no price rows, quotes are read from the copies later."""
    folder = ctx.dir("reserved_pages")
    stamp = snapshot_stamp()
    failed: list[str] = []
    for name, url in PAGES.items():
        try:
            ctx.fetch.save(url, folder / f"{stamp}_{name}.html")
        except FetchError as error:
            log.warning("reserved page %s: %s", name, error)
            failed.append(name)
    if len(failed) == len(PAGES):
        raise FetchError("no reserved price page could be read")
    return []
