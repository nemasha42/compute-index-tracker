"""Small helpers shared by the source modules."""

from __future__ import annotations

import csv
import io
import json
from collections.abc import Iterator

from ..context import Context
from ..net import utc_stamp


def csv_records(text: str) -> Iterator[dict[str, str]]:
    yield from csv.DictReader(io.StringIO(text))


def hf_files(ctx: Context, dataset: str) -> list[str]:
    """Paths in a public Hugging Face dataset, following the listing's pages."""
    url: str | None = (f"https://huggingface.co/api/datasets/{dataset}/tree/main"
                       "?recursive=true&limit=1000")
    paths: list[str] = []
    while url:
        response = ctx.fetch.request(url)
        paths += [e["path"] for e in json.loads(response.content) if e["type"] == "file"]
        url = response.links.get("next", {}).get("url")
    return paths


def hf_url(dataset: str, path: str) -> str:
    return f"https://huggingface.co/datasets/{dataset}/resolve/main/{path}"


def day_of(stamp: object) -> str:
    """YYYY-MM-DD from an ISO timestamp, date or datetime."""
    return str(stamp)[:10]


def snapshot_stamp() -> str:
    """Filename-safe time for a new live snapshot."""
    return utc_stamp().replace(":", "")
