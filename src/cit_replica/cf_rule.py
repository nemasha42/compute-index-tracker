"""E64: does the rule of the CF Benchmarks draft H100 index reproduce any of our three?

CF Benchmarks' draft "CF H100 Neo-Cloud GPU Compute Index" (version 1.0, 28 July 2026) is a
fourth index, published in full: every on-demand H100 SXM quote of a named panel, equal
weights with a 25% cap per provider, a 33% gate on a provider's own move, a 60% gate
against the panel median (reinstated within 30%), at least five providers, no smoothing.
It is rebuilt here from the SkyPilot catalogue history at 16:30 New York and compared with
the published series. Nothing is fitted except the one scale of the second error figure.
The catalogues cannot say which Vast.ai hosts are verified. Development dates only.
"""

import csv
import io
import logging
from bisect import bisect_right
from datetime import date

import numpy as np

from cit_replica import asof, levels_ornn, sd_data
from cit_replica.ceiling import FIRST, LAST, VALUES, Daily, desk_target
from cit_replica.levels import change_correlation
from cit_replica.smoothed import level_error

LOG = logging.getLogger(__name__)
DIRECT = ("hyperstack", "lambda", "paperspace", "nebius", "scaleway", "verda", "runpod", "vast")
PANEL = frozenset(DIRECT) | {"denvr", "digitalocean", "horizon", "imwt", "latitude",
                             "massedcompute", "voltagepark"}
RENAMED = {"lambdalabs": "lambda", "datacrunch": "verda"}
CAP, GATE, FAR, BACK, MINIMUM = 0.25, 0.33, 0.60, 0.30, 5
Quotes = dict[str, list[float]]


def sxm_quotes(catalogue: str, text: str) -> set[tuple[str, float, float]]:
    """(provider, GPUs, USD per GPU-hour) of every on-demand H100 quote that is not PCIe."""
    found: set[tuple[str, float, float]] = set()
    for record in csv.DictReader(io.StringIO(text)):
        name = (record.get("AcceleratorName") or "").upper()
        kind = record.get("InstanceType") or ""
        label = f"{name} {kind.upper()}"
        if name not in ("H100", "H100-SXM", "H100_SXM") or "PCIE" in label or "NVL" in label:
            continue
        if catalogue == "runpod" and not kind.endswith("_SECURE"):
            continue
        provider = kind.split("_")[0].lower() if catalogue == "shadeform" else catalogue
        provider = RENAMED.get(provider, provider)
        if provider not in PANEL:
            continue
        try:
            count = float(record.get("AcceleratorCount") or "")
            price = float(record.get("Price") or "")
        except ValueError:
            continue  # no on-demand price in this row
        if count > 0 and 0.05 < price / count < 100:
            found.add((provider, count, round(price / count, 4)))
    return found


def day_quotes(history: asof.History, day: date, parsed: dict[str, set]) -> Quotes:
    """Each provider's distinct quotes in the last catalogue commit before the cut-off."""
    moment = asof.CUTOFFS["16:30 NY"](day).timestamp()
    found = bisect_right(history.stamps, moment) - 1
    if found < 0 or moment - history.stamps[found] >= 86400:
        return {}
    files = history.repo.files(history.commits[found][1], "catalogs")
    seen: set[tuple[str, float, float]] = set()
    for catalogue in (*DIRECT, "shadeform"):
        blob = files.get(f"catalogs/v8/{catalogue}/vms.csv")
        if blob is None:
            continue
        key = f"{catalogue}:{blob}"
        if key not in parsed:
            parsed[key] = sxm_quotes(catalogue, history.repo.show(blob))
        seen |= parsed[key]
    out: Quotes = {}
    for provider, _, price in sorted(seen):
        out.setdefault(provider, []).append(price)
    return out


def capped_mean(quotes: Quotes, cap: float) -> float:
    """Equal weight per quote, one pass of the provider cap with pro-rata redistribution."""
    total = sum(len(v) for v in quotes.values())
    over = {p for p, v in quotes.items() if len(v) > cap * total}
    under = total - sum(len(quotes[p]) for p in over)
    if not over or under == 0:
        return float(np.mean([price for v in quotes.values() for price in v]))
    excess = sum(len(quotes[p]) - cap * total for p in over)
    weight = {p: cap * total / len(v) if p in over else 1 + excess / under
              for p, v in quotes.items()}
    return sum(weight[p] * sum(v) for p, v in quotes.items()) / total


class Screen:
    """The two automated gates, which remember who is excluded and each last accepted print."""

    def __init__(self) -> None:
        self.accepted: dict[str, float] = {}
        self.out: set[str] = set()

    def eligible(self, quotes: Quotes) -> Quotes:
        means = {p: float(np.mean(v)) for p, v in quotes.items()}
        jumped = {p for p, m in means.items() if p not in self.out and p in self.accepted
                  and abs(m / self.accepted[p] - 1) > GATE}
        inside = [m for p, m in means.items() if p not in jumped and p not in self.out]
        if not inside:
            return {}
        middle = float(np.median(inside))
        for provider, mean in means.items():
            away = abs(mean / middle - 1)
            if provider in self.out and away <= BACK:
                self.out.discard(provider)
            elif provider in jumped or away > FAR:
                self.out.add(provider)
        self.accepted.update({p: m for p, m in means.items() if p not in self.out})
        return {p: v for p, v in quotes.items() if p not in self.out}


def levels(history: asof.History, days: list[date], cap: float,
           parsed: dict[str, set]) -> tuple[np.ndarray, list[int]]:
    """The index on each day (carried when too few providers) and the eligible panel sizes."""
    screen, last = Screen(), float("nan")
    values, sizes = [], []
    for day in days:
        quotes = screen.eligible(day_quotes(history, day, parsed))
        sizes.append(len(quotes))
        if len(quotes) >= MINIMUM:
            last = capped_mean(quotes, cap)
        values.append(last)
    return np.array(values), sizes


def report(name: str, label: str, level: np.ndarray, sizes: list[int], target: Daily) -> None:
    days = sorted(target)
    published = np.array([target[d] for d in days])
    ratio = level / published - 1
    LOG.info("%s %s: unscaled error %.3f (mean gap %+.3f), later error with one scale %.3f, "
             "change correlation %+.2f, %s days, %s below five providers", name, label,
             np.sqrt(np.nanmean(ratio**2)), np.nanmean(ratio),
             level_error(level, published, len(days) // 2),
             change_correlation(level, target, 0.0), len(days),
             sum(size < MINIMUM for size in sizes))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    history = asof.History()
    parsed: dict[str, set] = {}
    targets = {"SDH100RT": sd_data.published("SDH100RT", (FIRST, LAST), VALUES),
               "DESKH100": desk_target("DESKH100"),
               "ORNNH100": levels_ornn.target("ORNNH100")}
    for name, target in targets.items():
        for label, cap in (("CF rule", CAP), ("CF rule without the cap", 1.0)):
            level, sizes = levels(history, sorted(target), cap, parsed)
            report(name, label, level, sizes, target)
        LOG.info("%s eligible providers: median %s, range %s to %s", name,
                 int(np.median(sizes)), min(sizes), max(sizes))


if __name__ == "__main__":
    main()
