"""E56: how much weight can the large clouds have inside SDH100RT?

If the index is w times the large-cloud sub-index plus (1 - w) times an average of the other
providers' H100 list prices, then w = (index - others) / (sub-index - others) on each day.
A negative w means the others' average already exceeds the index, so no large-cloud weight
helps. Averages are fixed beforehand (mean and median, per source and pooled, at least 5
providers). Ten September days; the December value is a holdout day and is not read.
"""

import logging
import statistics

from cit_replica.sd_hyperscaler import ROOT, published
from cit_replica.sd_neocloud import MINIMUM_PROVIDERS, load_panel

LOG = logging.getLogger(__name__)
OUTPUT = ROOT / "private/results/sd_hyperweight.txt"


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    index = published("SDH100RT")
    large = published("SDH100_HS")
    days = sorted(set(index) & set(large))
    header = (f"days {len(days)}: index {statistics.mean(index[d] for d in days):.2f}, "
              f"large clouds {statistics.mean(large[d] for d in days):.2f}")
    lines = [header]
    for source, panel in sorted(load_panel("H100").items()):
        for label, combine in (("mean", statistics.mean), ("median", statistics.median)):
            others = {d: combine(panel[d].values()) for d in days
                      if len(panel.get(d, {})) >= MINIMUM_PROVIDERS}
            if not others:
                lines.append(f"{source} {label}: fewer than {MINIMUM_PROVIDERS} providers")
                continue
            weights = [(index[d] - v) / (large[d] - v) for d, v in others.items()]
            lines.append(f"{source} {label}: days {len(others)}, others "
                         f"{statistics.mean(others.values()):.2f}, weight "
                         f"{statistics.mean(weights):+.2f} (from {min(weights):+.2f} "
                         f"to {max(weights):+.2f})")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("# individual research use\n" + "\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
