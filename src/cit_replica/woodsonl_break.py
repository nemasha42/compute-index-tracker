"""E80: does the August break in published/Vast.ai price show in the woodsonl asking prices?

Same before and after windows and the same measure as E35; the history is the daily on-demand
asking price of Vast.ai offers, the offer-weighted mean of the regional medians. The after
window ends where the data do, on 21 October.
"""

import csv
import datetime as dt
import logging
from collections.abc import Iterable

from cit_replica.levels_ornn import target
from cit_replica.vast_break import SERIES, shift
from cit_replica.woodsonl_listed import DATA, ROOT

LOG = logging.getLogger(__name__)
OUTPUT = ROOT / "private/results/woodsonl_break.txt"
MODELS = {"ORNNH100": "H100_SXM", "ORNNH200": "H200", "ORNNB200": "B200",
          "ORNNA100": "A100_SXM_80GB"}


def asking(rows: Iterable[dict[str, str]], model: str) -> dict[dt.date, float]:
    """Offer-weighted Vast.ai on-demand price by day."""
    totals: dict[dt.date, tuple[float, int]] = {}
    skipped = 0
    for row in rows:
        if (row["provider"] != "vast.ai" or row["gpu_model"] != model
                or row["rental_type"] != "on_demand"):
            continue
        try:
            day = dt.date.fromisoformat(row["date"])
            price = float(row["price_median_usd"])
            offers = int(row["n_offers"])
        except ValueError:
            skipped += 1
            continue
        value, count = totals.get(day, (0.0, 0))
        totals[day] = (value + price * offers, count + offers)
    if skipped:
        LOG.warning("%s unreadable rows skipped for %s", skipped, model)
    return {day: value / count for day, (value, count) in totals.items() if count > 0}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with DATA.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    lines = []
    for name in SERIES:
        published = target(name)
        prices = asking(rows, MODELS[name])
        ratios = {d: published[d] / prices[d] for d in published if d in prices}
        lines.append(f"{name} asking (woodsonl): {shift(ratios)}")
    text = "\n".join(lines)
    OUTPUT.write_text(text + "\n")
    LOG.info("%s", text)


if __name__ == "__main__":
    main()
