"""E95: should the Ornn H100 cell rule also hold PCIe and NVL cards as separate cells?

E29 found that pooling SXM and PCIe helped a simpler rule. Here each card type adds its
own cells to the E82 25/50/25 rule. Days already seen; the frozen E82 rule is unchanged.
"""

import logging

import numpy as np

from cit_replica.sd_replica import score
from cit_replica.vast_cells import PERIODS, VALUES, published, weighted
from cit_replica.vast_cells_weights import cells

LOG = logging.getLogger(__name__)
OUTPUT = VALUES.parent / "results/vast_cells_variants.txt"
SETS = {"SXM only (E82)": ("H100_SXM",), "SXM + PCIe": ("H100_SXM", "H100_PCIE"),
        "SXM + NVL": ("H100_SXM", "H100_NVL"),
        "SXM + PCIe + NVL": ("H100_SXM", "H100_PCIE", "H100_NVL")}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    history = published("ORNNH100")
    lines = []
    for label, models in SETS.items():
        for period in list(PERIODS)[:2]:
            first, last = PERIODS[period]
            days = sorted(d for d in history if first <= d <= last)
            held = [v for model in models for v in cells(model, days).values()]
            level = weighted(np.array([v[0] for v in held]), np.array([v[1] for v in held]))
            result = score(dict(zip(days, level, strict=True)), {d: history[d] for d in days})
            lines.append(f"{label} | {period}: {result.rmse_pct:.2f}% / "
                         f"{result.change_correlation:+.2f} ({result.days}d)")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
