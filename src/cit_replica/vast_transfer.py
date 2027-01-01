"""E34: apply the frozen E27 Ornn rule, unchanged, to Ornn series it was not built on.

Same rule as vast_holdout: mean of the 10th, median and 90th percentile price of rented,
verified Vast.ai GPUs over the publication date's New York day. Scale 1 is the primary
figure; the secondary scale is the median published/replica ratio up to ORNN_LAST.
Monthly ratios cover development days only, to compare drift across GPU types.
"""

import logging
from datetime import timedelta
from pathlib import Path

import numpy as np

from cit_replica.ceiling import ORNN_LAST, VALUES
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SERIES = {"ORNNH200": "H200", "ORNNA100": "A100_SXM4"}
OUTPUT = Path("private/results/vast_transfer.txt")


def monthly(level: np.ndarray, published: dict, days: list) -> str:
    ratio = np.array([published[d] for d in days]) / level
    parts = []
    for month in sorted({d.strftime("%Y-%m") for d in days}):
        values = ratio[[d.strftime("%Y-%m") == month for d in days]]
        values = values[np.isfinite(values)]
        if len(values):
            parts.append(f"{month}:{np.median(values):.3f}({len(values)})")
    return " ".join(parts)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    lines = []
    for name, model in SERIES.items():
        development = target(name)
        days = sorted(development)
        replica = mean3(model, KEY, days, 0, 24)
        ratio = np.array([development[d] for d in days]) / replica
        scale = float(np.nanmedian(ratio))
        unseen = {
            d: v
            for d, v in load_target(VALUES / "ornn_public.csv", name, "public").items()
            if d >= ORNN_LAST + timedelta(1)
        }
        for period, published in (("development", development), ("unseen", unseen)):
            level = mean3(model, KEY, sorted(published), 0, 24)
            for label, factor in (("scale 1", 1.0), (f"scale {scale:.4f}", scale)):
                error, corr, count = scores(level * factor, published)
                lines.append(
                    f"{name} {period} {label}: {min(published)}..{max(published)} days "
                    f"{count}/{len(published)} error {error:.4f} corr {corr:.3f}"
                )
        lines.append(f"{name} published/replica by month: "
                     f"{monthly(replica, development, days)}")
    text = "\n".join(lines)
    LOG.info(text)
    OUTPUT.write_text(text + "\n")


if __name__ == "__main__":
    main()
