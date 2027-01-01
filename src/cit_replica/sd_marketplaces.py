"""E94: the publisher's letter to the CFTC (2026-10-20) says H100 and B200 inputs come from
neocloud providers AND GPU marketplaces. Do marketplace providers improve the replica?

Fit on training, compare on validation. The holdout is spent and December is not read.
"""

import logging

from cit_replica.sd_data import PANEL_SOURCE, TRAIN, VALIDATION
from cit_replica.sd_replica import run, show

# One source per provider. Aggregator feeds (shadeform, primeintellect) stay excluded.
ADDED: dict[str, dict[str, str]] = {
    "+vast (skypilot)": {"vast.ai": "skypilot"},
    "+vast (hf_afhubbard)": {"vast.ai": "hf_afhubbard"},
    "+hyperbolic": {"hyperbolic": "skypilot"},
    "+mithril": {"mithril": "skypilot"},
    "+all three": {"vast.ai": "hf_afhubbard", "hyperbolic": "skypilot", "mithril": "skypilot"},
}


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    for series in ("SDH100RT", "SDB200RT"):
        for label, extra in {"neoclouds only": {}, **ADDED}.items():
            rows = run(series, TRAIN, VALIDATION, lags=(0,), sources={**PANEL_SOURCE, **extra})
            show(series, [r for r in rows if not r[0].startswith("BASELINE")], label)


if __name__ == "__main__":
    main()
