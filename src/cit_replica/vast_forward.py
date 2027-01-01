"""E59: score the frozen Ornn rules on days they have never seen (from 2026-12-29).

Three rules, all fixed before these days: the E27 rule (mean of the 10th, 50th and 90th
percentile rented, verified Vast.ai price over the New York day), its E29 candidate that
weights H100 SXM and PCIe levels by rented GPU count, and the E43 candidate that ends the
B200 window two hours after New York midnight. Added by E60, judged from 2026-12-30 only (12-29
was already seen): the square-root mean of the same three levels, and their 25/50/25
weighted average (proposed by the Codex review before any 12-30 value existed). Published values: private/values/
ornn_forward.csv.
"""

import csv
import logging
from datetime import date

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.vast_holdout import KEY
from cit_replica.vast_power import MIDDLE_HEAVY, power_mean, weighted_mean
from cit_replica.vast_refine import load, mean3, window

LOG = logging.getLogger(__name__)
FORWARD = VALUES / "ornn_forward.csv"
TAIL_RULES = ("square-root mean", "weights 25/50/25")
TAIL_RULES_FROM = date(2026, 12, 30)


def published(series: str) -> dict[date, float]:
    with FORWARD.open(newline="") as handle:
        return {date.fromisoformat(row["date"]): float(row["value"])
                for row in csv.DictReader(handle) if row["series"] == series}


def sxm_and_pcie(days: list[date]) -> np.ndarray:
    models = ("H100_SXM", "H100_PCIE")
    levels = np.array([mean3(model, KEY, days, 0, 24) for model in models])
    counts = np.array([window(load(model, "count")[KEY], days, 0, 24) for model in models])
    return (levels * counts).sum(axis=0) / counts.sum(axis=0)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    rules = (
        ("ORNNH100", "primary", lambda days: mean3("H100_SXM", KEY, days, 0, 24)),
        ("ORNNH100", "SXM and PCIe", sxm_and_pcie),
        ("ORNNB200", "primary", lambda days: mean3("B200", KEY, days, 0, 24)),
        ("ORNNB200", "window +2h", lambda days: mean3("B200", KEY, days, 2, 24)),
        ("ORNNH100", "square-root mean", lambda days: power_mean("H100_SXM", days, 0.5)),
        ("ORNNH200", "square-root mean", lambda days: power_mean("H200", days, 0.5)),
        ("ORNNH100", "weights 25/50/25",
         lambda days: weighted_mean("H100_SXM", days, MIDDLE_HEAVY)),
        ("ORNNB200", "weights 25/50/25",
         lambda days: weighted_mean("B200", days, MIDDLE_HEAVY)),
        ("ORNNH200", "weights 25/50/25",
         lambda days: weighted_mean("H200", days, MIDDLE_HEAVY)),
    )
    for series, label, rule in rules:
        values = published(series)
        first = TAIL_RULES_FROM if label in TAIL_RULES else date.min
        days = sorted(day for day in values if day >= first)
        if not days:
            LOG.info("%s %s: no scored days yet", series, label)
            continue
        actual = np.array([values[day] for day in days])
        miss = rule(days) / actual - 1
        for day, value in zip(days, miss, strict=True):
            LOG.info("%s %s %s: miss %+.2f%%", series, label, day, 100 * value)
        LOG.info("%s %s: %d days, error %.2f%%", series, label, len(days),
                 100 * float(np.sqrt(np.mean(miss ** 2))))


if __name__ == "__main__":
    main()
