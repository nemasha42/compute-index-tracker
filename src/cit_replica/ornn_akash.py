"""Score executed Akash H100 SXM lease rates against the published Ornn H100 history.

A day uses only leases opened on or before it. Ornn days from 2026-11-27 are not read.
"""

import csv
import logging
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from cit_replica.ornn_data import load_target

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
VALUES = ROOT / "private" / "values"
START = date(2026, 8, 1)
END = date(2026, 11, 26)
SPLIT = date(2026, 10, 1)


def load_leases(path: Path) -> dict[date, list[tuple[float, int]]]:
    """(USD per GPU hour, GPUs) for each day's new non-trial H100 SXM leases."""
    leases: dict[date, list[tuple[float, int]]] = {}
    with path.open() as handle:
        for row in csv.DictReader(handle):
            if row["source"] != "akash" or row["gpu"] != "H100 SXM":
                continue
            try:
                day = date.fromisoformat(row["day"])
                price = float(row["usd_per_gpu_hour"])
                count = int(row["gpu_count"])
            except ValueError:
                LOG.warning("unreadable lease row %s", row)
                continue
            leases.setdefault(day, []).append((price, count))
    return leases


def estimate(leases: dict[date, list[tuple[float, int]]], window: int, kind: str) -> dict[date, float]:
    out: dict[date, float] = {}
    day = START
    while day <= END:
        rows = [r for back in range(window) for r in leases.get(day - timedelta(back), [])]
        if rows:
            prices, counts = np.array(rows).T
            if kind == "median":
                out[day] = float(np.median(np.repeat(prices, counts.astype(int))))
            else:
                out[day] = float(np.average(prices, weights=counts))
        day += timedelta(1)
    return out


def rmse(model: dict[date, float], truth: dict[date, float], fit: list[date], test: list[date]) -> float:
    """Tracking error on test days with one multiplicative level fitted on fit days."""
    level = float(np.mean([truth[d] / model[d] for d in fit]))
    return float(np.sqrt(np.mean([(level * model[d] / truth[d] - 1) ** 2 for d in test])))


def change_corr(model: dict[date, float], truth: dict[date, float]) -> tuple[float, int]:
    days = [d for d in sorted(truth) if d in model and d - timedelta(1) in model and d - timedelta(1) in truth]
    a = [np.log(model[d] / model[d - timedelta(1)]) for d in days]
    b = [np.log(truth[d] / truth[d - timedelta(1)]) for d in days]
    return float(np.corrcoef(a, b)[0, 1]), len(days)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    truth: dict[date, float] = {}
    for copy in ("nov", "public"):
        path = VALUES / ("ornn_public.csv" if copy == "public" else "ornn.csv")
        for day, value in load_target(path, "ORNNH100", copy, END).items():
            if day >= START:
                truth[day] = value
    leases = load_leases(VALUES / "rentals.csv")
    LOG.info("published days %s (%s..%s)", len(truth), min(truth), max(truth))
    for window in (1, 3, 7, 14):
        for kind in ("mean", "median"):
            model = estimate(leases, window, kind)
            days = sorted(d for d in truth if d in model)
            early = [d for d in days if d < SPLIT]
            late = [d for d in days if d >= SPLIT]
            corr, pairs = change_corr(model, truth)
            LOG.info(
                "window %2s %-6s days %3s all %.2f%% later-half %.2f%% corr %+.2f on %s changes",
                window, kind, len(days), 100 * rmse(model, truth, days, days),
                100 * rmse(model, truth, early, late), corr, pairs,
            )
    flat = {d: 1.0 for d in truth}
    days = sorted(truth)
    LOG.info(
        "constant: all %.2f%% later-half %.2f%%",
        100 * rmse(flat, truth, days, days),
        100 * rmse(flat, truth, [d for d in days if d < SPLIT], [d for d in days if d >= SPLIT]),
    )


if __name__ == "__main__":
    main()
