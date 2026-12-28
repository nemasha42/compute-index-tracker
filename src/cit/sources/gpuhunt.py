from __future__ import annotations

import csv
import re
import zipfile
from collections.abc import Sequence
from dataclasses import replace
from io import BytesIO, StringIO

from ..http import Page, PoliteClient
from ..registry import Registry, Source
from . import ParseResult


def fetch(client: PoliteClient, cfg: Source) -> list[Page]:
    version = client.get(cfg.urls[0]).body.decode().strip()
    if not re.fullmatch(r"[a-zA-Z0-9_.-]+", version) or ".." in version:
        raise ValueError("version")
    page = client.get(cfg.urls[0].rsplit("/", 1)[0] + "/" + version + "/catalog.zip")
    data = StringIO()
    with zipfile.ZipFile(BytesIO(page.body)) as archive:
        for provider in cfg.allowed_providers or []:
            if provider in (cfg.drop_providers or []):
                continue
            member = "jarvislabs" if provider == "jarvis" else provider
            if member in (cfg.drop_providers or []):
                continue
            info = archive.getinfo(member + ".csv")
            if info.file_size > 20_000_000:
                raise ValueError("catalog size")
            rows = csv.DictReader(StringIO(archive.read(info).decode()))
            columns = ["location", "price", "gpu_count", "gpu_name", "spot"]
            writer = csv.DictWriter(data, fieldnames=["source_file", *columns])
            if not data.tell():
                writer.writeheader()
            for row in rows:
                client.check()
                writer.writerow({"source_file": info.filename, **{k: row[k] for k in columns}})

    return [replace(page, body=data.getvalue().encode())]


PARSER_VERSION = "1"


def parse(pages: Sequence[Page], cfg: Source, reg: Registry) -> ParseResult:
    page = pages[0]
    out = ParseResult(parser_version=PARSER_VERSION)
    for row in csv.DictReader(StringIO(page.body.decode("utf-8-sig"))):
        provider = (row.get("source_file") or "").removesuffix(".csv")
        if provider in (cfg.drop_providers or []):
            out.ignored += 1
            continue
        provider = {"jarvislabs": "jarvis"}.get(provider, provider)
        if provider in (cfg.drop_providers or []) or provider not in (cfg.allowed_providers or []):
            out.ignored += 1
            continue
        try:
            count = int(row["gpu_count"])
            if count < 1:
                raise ValueError("gpu_count")
            plan = {"True": "spot", "False": "on_demand"}[row["spot"]]
            out.price(
                cfg,
                reg,
                page,
                row["gpu_name"],
                row["price"],
                service="vm",
                amount="$" + row["price"],
                count=count,
                unit="instance_hour",
                plan=plan,
                provider=provider,
                location=row["location"],
            )
        except (KeyError, TypeError, ValueError) as exc:
            out.skipped.append(type(exc).__name__)
    return out
