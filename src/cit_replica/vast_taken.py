"""E78: do offers that disappear between snapshots (taken to be rentals) track Ornn?

Input: offer-level Vast.ai snapshots, about three a day, from a public tracker
(github.com/leonidas7806/gpu-price-tracker), kept in private/. An offer listed in one
snapshot and missing from the next is counted as rented at its last price.
"""

import csv
import itertools
import logging
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

import numpy as np

from cit_replica.ceiling import VALUES
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_ornn import NEW_YORK

LOG = logging.getLogger(__name__)
STORE = Path("private/raw/gh_trackers_20261230/leonidas7806/data")
SERIES = (("ORNNH100", "vast_h100_v2.csv"), ("ORNNB200", "vast_b200.csv"))
MAX_GAP_HOURS = 14
TRAIN_END = date(2026, 10, 31)
WINDOWS = (
    ("1-26 Nov", date(2026, 11, 1), date(2026, 11, 26)),
    ("27 Nov-28 Dec", date(2026, 11, 27), date(2026, 12, 28)),
)

Offers = dict[tuple[str, str], tuple[float, int, bool]]


def snapshots(path: Path) -> list[tuple[datetime, Offers]]:
    """Read the file into (time, {(machine, gpus): (price per GPU, gpus, verified)})."""
    out: dict[datetime, Offers] = defaultdict(dict)
    skipped = 0
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                stamp = datetime.fromisoformat(row["timestamp_utc"])
                price, gpus = float(row["dph_per_gpu"]), int(row["num_gpus"])
            except ValueError:
                skipped += 1
                continue
            key = (row["machine_id"], row["num_gpus"])
            out[stamp][key] = (price, gpus, row["verified"] == "verified")
    LOG.info("%s: %d snapshots, %d rows skipped", path.name, len(out), skipped)
    return sorted(out.items())


def taken(shots: list[tuple[datetime, Offers]],
          verified_only: bool) -> dict[date, list[tuple[float, int]]]:
    """(price, gpus) of offers gone by the next snapshot, under that snapshot's New York date."""
    out: dict[date, list[tuple[float, int]]] = defaultdict(list)
    for (before, old), (after, new) in itertools.pairwise(shots):
        if (after - before).total_seconds() > MAX_GAP_HOURS * 3600:
            continue
        for key, (price, gpus, verified) in old.items():
            if key not in new and (verified or not verified_only):
                out[after.astimezone(NEW_YORK).date()].append((price, gpus))
    return out


def listed(shots: list[tuple[datetime, Offers]],
           verified_only: bool) -> dict[date, list[tuple[float, int]]]:
    """Control: every listed offer of each day."""
    out: dict[date, list[tuple[float, int]]] = defaultdict(list)
    for stamp, offers in shots:
        out[stamp.astimezone(NEW_YORK).date()].extend(
            (p, g) for p, g, verified in offers.values() if verified or not verified_only)
    return out


def weighted(rows: list[tuple[float, int]], trim: float) -> float:
    """Mean price weighted by GPUs, prices clipped to the trim and 1-trim GPU quantiles."""
    prices = np.repeat([p for p, _ in rows], [g for _, g in rows])
    low, high = np.quantile(prices, [trim, 1 - trim])
    return float(np.clip(prices, low, high).mean())


def report(label: str, daily: dict[date, list[tuple[float, int]]], trim: float,
           history: dict[date, float]) -> None:
    """Scale on days to TRAIN_END; log error and correlation on the later windows."""
    days = sorted(d for d in history if daily.get(d))
    level = np.array([weighted(daily[d], trim) for d in days])
    published = np.array([history[d] for d in days])
    train = np.array([d <= TRAIN_END for d in days])
    scale = float(np.exp(np.mean(np.log(published[train] / level[train]))))
    parts = [f"scale {scale:.3f}"]
    for name, first, last in WINDOWS:
        chosen = np.array([first <= d <= last for d in days])
        x, y = scale * level[chosen], published[chosen]
        error = float(np.sqrt(np.mean((x / y - 1) ** 2)))
        corr = float(np.corrcoef(np.diff(x) / x[:-1], np.diff(y) / y[:-1])[0, 1])
        parts.append(f"{name} {100 * error:.2f}% / {corr:.3f} ({chosen.sum()}d)")
    LOG.info("  %-34s %s", label, " | ".join(parts))


def main() -> None:
    """Score taken offers and, as a control, all listed offers against Ornn."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for series, name in SERIES:
        later = load_target(VALUES / "ornn_public.csv", series, "public")
        history: dict[date, float] = {**later, **target(series)}
        shots = snapshots(STORE / name)
        for verified_only in (True, False):
            who = "verified" if verified_only else "all hosts"
            for kind, build in (("taken", taken), ("listed", listed)):
                for trim in (0.0, 0.1):
                    report(f"{series} {kind} {who} trim {trim}",
                           build(shots, verified_only), trim, history)


if __name__ == "__main__":
    main()
