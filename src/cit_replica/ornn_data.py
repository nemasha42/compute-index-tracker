"""Read isolated histories and stream venue snapshots."""

import csv
import logging
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np

Series = dict[date, float]
Inputs = dict[str, Series]


class Published(dict[date, float]):
    """Scoring-only history."""


def load_target(path: Path, series: str, copy: str, end: date = date.max) -> Published:
    tag = {"public": "data.ornn.com", "nov": "shivmuru", "may": "nishantforchess"}[copy]
    result = Published()
    skipped = 0
    with path.open() as f:
        for row in csv.DictReader(f):
            if row["series"] != series or tag not in row["source_url"]:
                continue
            try:
                day = date.fromisoformat(row["date"])
                if day > end:
                    continue
                value = float(row["value"])
                if not np.isfinite(value) or value <= 0:
                    raise ValueError
            except ValueError:
                skipped += 1
                continue
            if result.setdefault(day, value) != value:
                raise ValueError(f"conflicting date {day}")
    logging.getLogger(__name__).info("target skipped %d", skipped)
    return result


def load_inputs(path: Path, gpu: str, start: date, end: date) -> Inputs:
    groups: dict[tuple[str, date], list[tuple[float, int]]] = defaultdict(list)
    skipped: Counter[str] = Counter()
    with path.open() as f:
        for r in csv.DictReader(f):
            model = r["gpu_model"]
            if not model.startswith(gpu):
                skipped["other GPU"] += 1
                continue
            key = "/".join(r[k] for k in ("source", "provider", "gpu_model", "term"))
            if "ornn" in key.lower() or "ocpi" in key.lower():
                raise ValueError("published input")
            try:
                d = date.fromisoformat(r["observed_date"])
                if not start <= d <= end:
                    skipped["outside"] += 1
                    continue
                available = r["available"].lower()
                if available not in ("", "true", "false") and not np.isfinite(
                    float(available)
                ):
                    raise ValueError
                price = float(r["usd_per_gpu_hour"])
                count = int(r["gpu_count"] or "0")
                if count < 0 or price <= 0 or not np.isfinite(price):
                    raise ValueError
            except ValueError:
                skipped["invalid"] += 1
                continue
            groups[key, d].append((price, count))

    out: Inputs = defaultdict(dict)
    for (name, day), rows in groups.items():
        rows.sort()
        out[name + "/min"][day] = rows[0][0]
        if any(n == 0 for _, n in rows):
            skipped["median missing volume"] += 1
            continue
        half = sum(n for _, n in rows) / 2
        for price, n in rows:
            half -= n
            if half <= 0:
                out[name + "/median"][day] = price
                break
    logging.getLogger(__name__).warning("snapshot skips %s", skipped)
    return out
