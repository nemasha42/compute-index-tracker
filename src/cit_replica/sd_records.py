"""Input-only stock diagnostic. Run with python -m cit_replica.sd_records."""
import csv
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median

Record = tuple[date, str, str, str, float, bool, str]

# Working classifications, not evidence of title to individual machines.
GROUPS = {
    "A": "crusoe denvr digitalocean gcore hyperstack jarvislabs lambda latitude.sh "
         "massedcompute nebius paperspace scaleway sesterce verda voltagepark vultr",
    "B additions (presumed resellers)": "aquanode cloudgpu empiriolabs everxcloud gpuai "
         "gpuwerk imwt lyceum nebulablock novita oblivus quantacloud paraloncloud runcrate "
         "thunder_compute trooper voltagegpu",
    "hyperscaler": "aws gcp",
    "marketplace or distributed host network": "akash clore cloudrift excesssupply fluence "
         "hyperbolic io.net lium matpool nosana openrelay spheron targon vast.ai",
    "mixed marketplace without host identifiers": "runpod",
    "managed application, inference or sandbox": "daytona deepinfra hostinger huggingface",
}
PROVIDERS = {group: [name.replace("_", " ") for name in names.split()]
             for group, names in GROUPS.items()}


def daily(records: list[Record], rentable: bool) -> dict[date, float]:
    prices: dict[tuple[date, str], list[float]] = defaultdict(list)
    for day, provider, _, _, price, available, _ in records:
        if available or not rentable:
            prices[day, provider].append(price)
    providers = {row[1] for row in records}
    day = min(row[0] for row in records)
    end = max(row[0] for row in records)
    last: dict[str, tuple[date, float]] = {}
    result = {}
    while day <= end:
        for provider in providers:
            if (day, provider) in prices:
                last[provider] = day, mean(prices[day, provider])
        active = [value for seen, value in last.values() if (day - seen).days <= 30]
        if len(active) >= 5:
            result[day] = mean(active)
        day += timedelta(days=1)
    return result


def main() -> None:
    rows = []
    with Path("private/raw/prices.csv").open(newline="") as handle:
        for row in csv.reader(handle):
            day, provider, model, count, _, term, amount, stock, source, _ = row
            if day < "2026-11-19" or term != "on_demand" or model[:4] not in ("H100", "A100", "B200"):
                continue
            if source not in ("hf_united_compute", "skypilot"):
                continue
            try:
                price = float(amount)
            except ValueError as error:
                raise ValueError(f"Invalid price for {provider} on {day}") from error
            rows.append((date.fromisoformat(day), provider, model, count, price, stock == "true", source))
    united = [row for row in rows if row[-1] == "hf_united_compute"]
    unknown = {row[1] for row in united}.difference(*PROVIDERS.values())
    if unknown:
        raise ValueError(sorted(unknown))
    cards: dict[tuple[date, str, str, str], set[float]] = defaultdict(set)
    for day, provider, model, count, price, _, source in rows:
        if source == "skypilot":
            cards[day, provider, model, count].add(price)
    checked: set[str] = set()
    for day, provider, model, count, price, _, _ in sorted(united):
        quotes = cards.get((day, provider, model, count))
        if quotes and provider not in checked:
            print(day, provider, model, count, price, sorted(quotes))
            checked.add(provider)
    days = {row[0] for row in united}
    print(min(days), max(days), len(days))
    members: list[str] = []
    for panel, names in zip("AB", list(PROVIDERS.values())[:2], strict=True):
        members.extend(names)
        for family in ("H100", "A100", "B200"):
            records = [row for row in united if row[1] in members and row[2].startswith(family)]
            for rentable in (True, False):
                series = daily(records, rentable)
                moves = [abs(value / series[day - timedelta(days=1)] - 1)
                         for day, value in series.items() if day - timedelta(days=1) in series]
                print(panel, family, rentable, len(series), len(moves),
                      sum(move > 1e-12 for move in moves), median(moves) if moves else None)


if __name__ == "__main__":
    main()
