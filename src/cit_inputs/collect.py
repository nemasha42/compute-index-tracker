"""Run every source and append new rows: `python -m cit_inputs.collect`."""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Callable, Mapping
from pathlib import Path

from .context import Context
from .model import Row, append_rows
from .net import Fetcher
from .sources import (
    aws,
    azure,
    fsdl,
    gpuhunt,
    hf,
    hlynge,
    markets,
    medienor,
    rented,
    reserved,
    skypilot,
    toolshed,
    wayback,
)

log = logging.getLogger("cit_inputs")

Source = Callable[[Context], list[Row]]

SOURCES: dict[str, Source] = {
    "skypilot": skypilot.collect,
    "fsdl": fsdl.collect,
    "medienor": medienor.collect,
    "wayback": wayback.collect,
    "aws_pricelist": aws.collect,
    "azure_retail": azure.collect,
    "gpuhunt": gpuhunt.collect,
    "clore_api": markets.collect_clore,
    "akash_api": markets.collect_akash,
    "hlynge": hlynge.collect,
    "toolshed": toolshed.collect,
    "hf_afhubbard": hf.collect_afhubbard,
    "hf_united_compute": hf.collect_united,
    "hf_kingy": hf.collect_kingy,
    "hf_computemarketprice": hf.collect_cmp,
    "hf_gpurentalprices": hf.collect_grp,
    "hf_tanod": hf.collect_tanod,
    "hf_lantern": hf.collect_lantern,
    "reserved_pages": reserved.collect,
    "vast_rented": rented.collect_vast_rented,
    "clore_rented": rented.collect_clore_rented,
}


def run(ctx: Context, table: Path, sources: Mapping[str, Source]) -> dict[str, str]:
    """Collect each source in turn. A failure is recorded and never stops the others."""
    results: dict[str, str] = {}
    for name, source in sources.items():
        try:
            rows = source(ctx)
            added = append_rows(table, rows)
        except Exception as error:  # the run must survive any single source
            log.exception("source %s failed", name)
            results[name] = f"failed: {type(error).__name__}: {error}"
            continue
        results[name] = f"{len(rows)} rows read, {added} appended"
        log.info("%s: %s", name, results[name])
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=Path("private/raw"))
    parser.add_argument("--since", default="2024-01-01")
    parser.add_argument("--only", nargs="*", choices=sorted(SOURCES))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", stream=sys.stderr)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    ctx = Context(raw=args.raw, fetch=Fetcher(), since=args.since)
    chosen = {n: SOURCES[n] for n in (args.only or SOURCES)}
    for name, result in run(ctx, args.raw / "prices.csv", chosen).items():
        print(f"{name}: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
