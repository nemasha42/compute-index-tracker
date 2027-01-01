"""E24: the E23 level test applied to Ornn H100 and B200.

Same candidates, same greedy mix, same split points. H100 is run twice: on every H100
variant, and on rows labelled SXM only (the index is SXM). Development dates to
2026-11-26; the later Ornn holdout is not read.
"""

import logging

import numpy as np

from cit_replica import movers
from cit_replica.ceiling import FIRST, ORNN_LAST, VALUES, Daily
from cit_replica.levels import (
    SPLITS,
    candidates,
    change_correlation,
    mixture,
    steadiest,
)
from cit_replica.ornn_data import load_target
from cit_replica.smoothed import level_error

LOG = logging.getLogger(__name__)
PANELS = (("ORNNH100", "H100"), ("ORNNH100", "H100-SXM"), ("ORNNB200", "B200"))


def target(name: str) -> Daily:
    """Development history: the long spreadsheet copy, filled from the publisher's feed."""
    out: Daily = {}
    for copy, file in (("public", "ornn_public.csv"), ("nov", "ornn.csv")):
        out.update(load_target(VALUES / file, name, copy, ORNN_LAST))
    return {day: value for day, value in out.items() if day >= FIRST}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name, gpu in PANELS:
        history = target(name)
        published = np.array([history[d] for d in sorted(history)])
        half = len(published) // 2
        levels = candidates(movers.load(gpu), history)
        LOG.info("%s from %s rows: %s days, %s candidates, flat line %.3f", name, gpu,
                 len(published), len(levels),
                 level_error(np.ones_like(published), published, half))
        if not levels:
            continue
        chosen = steadiest(levels, published, half)
        LOG.info("  single %s: later error %.3f, correlation %+.2f", chosen,
                 level_error(levels[chosen], published, half),
                 change_correlation(levels[chosen], history))
        for split in (0.5, *SPLITS):
            cut = int(len(published) * split)
            mixed, used = mixture(levels, published, cut)
            LOG.info("  mix at split %.1f: later error %.3f, correlation %+.2f; %s", split,
                     level_error(mixed, published, cut),
                     change_correlation(mixed, history, split),
                     " + ".join(f"{share:.3f} x {key}" for key, share in used.items()))


if __name__ == "__main__":
    main()
