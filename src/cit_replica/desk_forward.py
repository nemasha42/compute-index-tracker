"""E86: score the Desk mixes frozen in E66 on days from 2026-12-30, never seen before."""

import logging
from datetime import date

import numpy as np

from cit_replica import ceiling, movers, rules
from cit_replica.ceiling import VALUES
from cit_replica.desk_december import SERIES_GPUS, mixed_level
from cit_replica.desk_live import live_mix

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/desk_forward.txt"
FIRST_DAY = date(2026, 12, 30)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    frozen = {series: live_mix(series) for series in SERIES_GPUS}
    ceiling.LAST = movers.LAST = rules.LAST = date(2027, 12, 31)
    lines = []
    for series, (weights, scale) in frozen.items():
        target = ceiling.desk_target(series)
        days = sorted(target)
        level = mixed_level(series, weights, days) / scale  # scale is mix over published
        miss = {d: v / target[d] - 1 for d, v in zip(days, level, strict=True) if d >= FIRST_DAY}
        lines.append(f"{series} scale {scale:.6f}: " + (", ".join(
            f"{d} miss {100 * m:+.2f}%" for d, m in miss.items()) or "no scored days yet"))
        if miss:
            error = float(np.sqrt(np.mean(np.square(list(miss.values())))))
            lines.append(f"{series}: {len(miss)} days, error {100 * error:.2f}%")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
