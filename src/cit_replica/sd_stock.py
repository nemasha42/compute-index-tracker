"""E12: does stock movement at Hyperstack, Scaleway and DigitalOcean explain SDH100RT moves?

Development use of 2026-09-16..11-30 (already spent as holdout). Run:
`PYTHONPATH=src .venv/bin/python -m cit_replica.sd_stock`
"""

from __future__ import annotations

import datetime as dt
from collections import defaultdict
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq  # type: ignore[import-untyped]

from . import sd_data

HOURLY = Path("private/raw/hf_gpucompare_stock/hourly.parquet")
WINDOW = (dt.date(2026, 9, 16), dt.date(2026, 11, 30))
# gpu.compare provider name -> panel name
STOCKED = {"hyperstack": "hyperstack", "scaleway": "scaleway", "digitalocean": "do"}
DAY = dt.timedelta(days=1)


def shares(gpu: str) -> dict[str, sd_data.Series]:
    """Share of each provider's on-demand listing-hours that were in stock, per day."""
    table = pq.read_table(HOURLY, columns=["hour_utc", "provider", "stock", "purchase_model"],
                          filters=[("gpu_family", "=", gpu)])
    counts: dict[tuple[str, dt.date], list[int]] = defaultdict(lambda: [0, 0])
    for row in table.to_pylist():
        if row["purchase_model"] != "on_demand" or row["provider"] not in STOCKED:
            continue
        cell = counts[STOCKED[row["provider"]], row["hour_utc"].date()]
        cell[0] += row["stock"] == "in_stock"
        cell[1] += 1
    out: dict[str, sd_data.Series] = defaultdict(dict)
    for (provider, day), (stocked, total) in counts.items():
        out[provider][day] = stocked / total
    return dict(out)


def mean(prices: dict[str, sd_data.Series], stock: dict[str, sd_data.Series],
         weighted: bool) -> sd_data.Series:
    """Mean over providers; a provider with stock history is weighted by its share."""
    out: sd_data.Series = {}
    for day in sorted({d for series in prices.values() for d in series}):
        total = weight = 0.0
        for provider, series in prices.items():
            if day not in series:
                continue
            w = stock.get(provider, {}).get(day, 1.0) if weighted else 1.0
            total += w * series[day]
            weight += w
        if weight > 0:
            out[day] = total / weight
    return out


def correlation(model: sd_data.Series, target: sd_data.Series, lag: int = 0) -> tuple[float, int]:
    """Pearson correlation of one-day log changes; `lag` days shifts the model back."""
    pairs = []
    for day in sorted(target):
        then = day - lag * DAY
        if day - DAY in target and then in model and then - DAY in model:
            pairs.append((np.log(model[then] / model[then - DAY]),
                          np.log(target[day] / target[day - DAY])))
    x, y = np.array(pairs).T
    if x.std() == 0 or y.std() == 0:
        return float("nan"), len(pairs)
    return float(np.corrcoef(x, y)[0, 1]), len(pairs)


def main() -> None:
    for series, gpu in sd_data.SERIES.items():
        prices = sd_data.provider_means(sd_data.panel_records(gpu, WINDOW))
        target = sd_data.published(series, WINDOW)
        stock = shares(gpu)
        used = sorted(set(stock) & set(prices))
        print(f"{series}: {len(prices)} providers, stock history for {used}")
        for name, weighted in (("unweighted", False), ("stock weighted", True)):
            model = mean(prices, stock, weighted)
            for lag in (0, 1):
                corr, n = correlation(model, target, lag)
                print(f"  {name}, lag {lag}: corr {corr:+.2f} on {n} changes")
        for provider in used:
            share = {d: 1.0 + v for d, v in stock[provider].items()}
            corr, n = correlation(share, target)
            print(f"  {provider} stock share alone: corr {corr:+.2f} on {n} changes")


if __name__ == "__main__":
    main()
