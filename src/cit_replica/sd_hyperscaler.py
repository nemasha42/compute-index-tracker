"""E53: do the four hyperscalers' on-demand list prices give SDH100_HS, the H100 sub-index?

Rules are fixed before scoring, with no fitted scale: each provider's value is its mean (or
median) on-demand H100 price per GPU over its regions, and the four providers are combined by
their mean or median. US regions and all regions, two price sources. Ten September days; the
December value in the same file is a holdout day and is not read.

E54 adds one-year reserved prices, which are held only for AWS (price list of 28 July 2026,
us-east-1, convertible, no upfront: the only one-year no-upfront class listed)
and Azure (retail API, eastus, fetched in December; its effective date
is December 2023). Both are read as unchanged in September.
"""

import csv
import json
import logging
import statistics
from collections import defaultdict
from datetime import date
from pathlib import Path

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
VALUES = ROOT / "private/research/github_index_values_new.csv"
PRICES = ROOT / "private/raw/prices.csv"
OUTPUT = ROOT / "private/results/sd_hyperscaler.txt"
PROVIDERS = ("aws", "azure", "gcp", "oracle")
SOURCES = ("skypilot", "hf_afhubbard")
FIRST = date(2026, 9, 1)
LAST = date(2026, 9, 30)
AWS_LIST = ROOT / "private/raw/aws_pricelist/20260728175247_us-east-1.csv"
AZURE_FILES = "*_Standard_ND96isr_H100_v5_0.json"
AZURE_DIR = ROOT / "private/raw/azure_retail"
GPUS = 8
HOURS_PER_YEAR = 8760
US_PREFIXES = ("us-", "eastus", "westus", "centralus", "southcentralus", "northcentralus",
               "westcentralus")

Prices = dict[tuple[str, str, date], dict[str, list[float]]]


def published(series: str) -> dict[date, float]:
    """Values of one series in the window."""
    with VALUES.open(newline="") as handle:
        next(handle)
        out: dict[date, float] = {}
        for row in csv.DictReader(handle):
            if row["series"] != series:
                continue
            day = date.fromisoformat(row["date"])
            if FIRST <= day <= LAST:
                out[day] = float(row["value"])
    return out


def load_prices() -> Prices:
    """On-demand H100 prices by (source, provider, day) and region."""
    out: Prices = defaultdict(lambda: defaultdict(list))
    skipped = 0
    first, last = FIRST.isoformat(), LAST.isoformat()
    with PRICES.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if (row["source"] not in SOURCES or row["provider"] not in PROVIDERS
                    or row["gpu_model"] != "H100" or row["term"] != "on_demand"
                    or not first <= row["observed_date"] <= last):
                continue
            try:
                price = float(row["usd_per_gpu_hour"])
            except ValueError:
                skipped += 1
                continue
            key = (row["source"], row["provider"], date.fromisoformat(row["observed_date"]))
            out[key][row["region"]].append(price)
    LOG.info("%s unreadable price rows skipped", skipped)
    return out


def rule_value(prices: Prices, source: str, day: date, us_only: bool,
               inner: str, outer: str) -> float | None:
    """One rule's value on a day, or None when a provider has no price."""
    middle = {"mean": statistics.mean, "median": statistics.median}
    values = []
    for provider in PROVIDERS:
        regions = prices.get((source, provider, day), {})
        chosen = [statistics.mean(v) for region, v in regions.items()
                  if not us_only or region.startswith(US_PREFIXES)]
        if not chosen:
            return None
        values.append(middle[inner](chosen))
    return middle[outer](values)


def aws_prices() -> tuple[float, float]:
    """On-demand and one-year no-upfront price per GPU-hour of p5.48xlarge Linux."""
    found: dict[str, float] = {}
    with AWS_LIST.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if (row["Instance Type"] != "p5.48xlarge" or row["Operating System"] != "Linux"
                    or row["Tenancy"] != "Shared" or row["CapacityStatus"] != "Used"
                    or row["Pre Installed S/W"] != "NA" or row["Unit"] != "Hrs"):
                continue
            if row["TermType"] == "OnDemand" and row["MarketOption"] == "OnDemand":
                found["on_demand"] = float(row["PricePerUnit"]) / GPUS
            elif (row["LeaseContractLength"] == "1yr" and row["PurchaseOption"] == "No Upfront"
                    and row["OfferingClass"] == "convertible"):
                found["reserved"] = float(row["PricePerUnit"]) / GPUS
    return found["on_demand"], found["reserved"]


def azure_prices() -> tuple[float, float]:
    """On-demand and one-year reservation price per GPU-hour of ND96isr H100 v5 Linux."""
    newest = max(AZURE_DIR.glob(AZURE_FILES))
    data = json.loads(newest.read_text())
    found: dict[str, float] = {}
    for item in data["Items"] if isinstance(data, dict) else data:
        if (item["armRegionName"] != "eastus" or "Windows" in item["productName"]
                or any(x in item["skuName"] for x in ("Spot", "Low Priority"))):
            continue
        if item["type"] == "Consumption":
            found["on_demand"] = float(item["retailPrice"]) / GPUS
        elif item.get("reservationTerm") == "1 Year":
            found["reserved"] = float(item["retailPrice"]) / HOURS_PER_YEAR / GPUS
    return found["on_demand"], found["reserved"]


def reserved_rules(target: dict[date, float]) -> list[str]:
    """Score fixed blends of AWS and Azure on-demand and one-year reserved prices."""
    aws_od, aws_1y = aws_prices()
    azure_od, azure_1y = azure_prices()
    rules = {"AWS+Azure reserved 1y": [aws_1y, azure_1y],
             "AWS+Azure on-demand and 1y": [aws_od, aws_1y, azure_od, azure_1y],
             "AWS on-demand and 1y": [aws_od, aws_1y]}
    lines = [(f"per GPU-hour on-demand/1y: AWS {aws_od:.2f}/{aws_1y:.2f}, "
              f"Azure {azure_od:.2f}/{azure_1y:.2f}")]
    for label, prices in rules.items():
        estimate = statistics.mean(prices)
        error = statistics.mean((estimate / v - 1) ** 2 for v in target.values()) ** 0.5
        lines.append(f"{label}: value {estimate:.2f}, error {100 * error:.2f}%")
    return lines


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    target = published("SDH100_HS")
    prices = load_prices()
    lines = [f"SDH100_HS days: {len(target)}, {min(target.values())}-{max(target.values())}"]
    for source in SOURCES:
        for us_only in (True, False):
            for inner in ("mean", "median"):
                for outer in ("mean", "median"):
                    pairs = []
                    for day, value in target.items():
                        estimate = rule_value(prices, source, day, us_only, inner, outer)
                        if estimate is not None:
                            pairs.append((estimate, value))
                    label = f"{source:13s} {'US ' if us_only else 'all'} {inner}/{outer}"
                    if not pairs:
                        lines.append(f"{label}: no days with all four providers")
                        continue
                    error = statistics.mean((e / v - 1) ** 2 for e, v in pairs) ** 0.5
                    lines.append(f"{label}: days {len(pairs)}, value "
                                 f"{statistics.mean(e for e, _ in pairs):.2f}, "
                                 f"error {100 * error:.2f}%")
    lines.extend(reserved_rules(target))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("# individual research use\n" + "\n".join(lines) + "\n")
    LOG.info("\n".join(lines))


if __name__ == "__main__":
    main()
