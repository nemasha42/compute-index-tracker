"""E50: the frozen E27 Ornn rule on H200 days it has never seen (06-08 to 09-29).

The values come from a third party's public copy (SystemCapital/AI-Dashboard), found
after the rule was fixed. Same rule as vast_transfer, scale 1, no fitted number.
"""

import csv
import logging
from datetime import date

from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
SOURCE = "private/research/github_index_values_new.csv"


def published() -> dict[date, float]:
    with open(SOURCE) as handle:
        rows = csv.DictReader(line for line in handle if not line.startswith("#"))
        return {date.fromisoformat(r["date"]): float(r["value"])
                for r in rows if r["series"] == "ORNNH200"}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    history = published()
    days = sorted(history)
    level = mean3("H200", KEY, days, 0, 24)
    error, corr, count = scores(level, history)
    LOG.info("ORNNH200 %s..%s days %s/%s error %.4f corr %.3f", days[0], days[-1], count,
             len(days), error, corr)
    for month in sorted({d.strftime("%Y-%m") for d in days}):
        part = {d: history[d] for d in days if d.strftime("%Y-%m") == month}
        error, corr, count = scores(mean3("H200", KEY, sorted(part), 0, 24), part)
        LOG.info("  %s days %s error %.4f corr %.3f", month, count, error, corr)


if __name__ == "__main__":
    main()
