"""E85: is the error left in the E82 cell rule mostly a constant level offset?

Splits the error of the frozen 25/50/25 cell rule into its mean (offset) and scatter, then
asks whether an offset measured on August to 26 November would have helped on later days.
"""

import logging

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.sd_replica import score
from cit_replica.vast_cells import PERIODS, SERIES, cell_level, published

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_bias.txt"


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    early, late = list(PERIODS)[:2]
    lines = []
    for name, model in SERIES.items():
        history = published(name)
        offset = 0.0
        for period in (early, late):
            first, last = PERIODS[period]
            days = sorted(d for d in history if first <= d <= last)
            replica = cell_level(model, days, "25/50/25")
            ratio = np.array([v / history[d] - 1 for d, v in zip(days, replica, strict=True)])
            usable = ratio[np.isfinite(ratio)]
            lines.append(f"{name} {period}: offset {usable.mean() * 100:+.2f}%, "
                         f"scatter {usable.std() * 100:.2f}%")
            if period == early:
                offset = float(usable.mean())
                continue
            part = {d: history[d] for d in days}
            fixed = score(dict(zip(days, replica / (1 + offset), strict=True)), part)
            lines.append(f"{name} {period} with the earlier offset removed: "
                         f"{fixed.rmse_pct:.2f}% / {fixed.change_correlation:+.2f}")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
