"""E66: the E23 Desk mix built only from price series still published when building ends.

E65 found that two of the three mixes could not be run because an input had stopped. A
series is now eligible only if it was observed in the last RECENT days to DEVELOPMENT_END.
Weights and scale come from days to DEVELOPMENT_END. December was already seen in E65, so
its figures are descriptive; the frozen rules are judged on days from 2026-12-30.
"""

import logging
from datetime import date, timedelta

import numpy as np

from cit_replica import ceiling, movers, rules
from cit_replica.desk_december import (
    DEVELOPMENT_END,
    END,
    SERIES_GPUS,
    mixed_level,
    score,
)
from cit_replica.levels import candidates, mixture

LOG = logging.getLogger(__name__)
RECENT = 14


def live_mix(series: str) -> tuple[dict[str, float], float]:
    """Weights and scale of the mix over series observed shortly before building ends."""
    ceiling.LAST = movers.LAST = rules.LAST = DEVELOPMENT_END
    target = ceiling.desk_target(series)
    days = sorted(target)
    published = np.array([target[d] for d in days])
    since: date = DEVELOPMENT_END - timedelta(RECENT)
    inputs = {name: daily for name, daily in movers.load(SERIES_GPUS[series], lag=1).items()
              if any(d > since for d in daily)}
    half = len(published) // 2
    level, weights = mixture(candidates(inputs, target), published, half)
    ratio = level[:half] / published[:half]
    return weights, float(np.median(ratio[np.isfinite(ratio)]))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    frozen = {series: live_mix(series) for series in SERIES_GPUS}
    ceiling.LAST = movers.LAST = rules.LAST = END
    for series, (weights, scale) in frozen.items():
        target = ceiling.desk_target(series)
        LOG.info("%s frozen: scale %.6f; %s", series, scale,
                 " + ".join(f"{value:.3f} x {name}" for name, value in weights.items()))
        score(f"{series} live mix", mixed_level(series, weights, sorted(target)), target)


if __name__ == "__main__":
    main()
