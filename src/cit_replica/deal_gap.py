"""E68: how far publicly disclosed term-contract rates sit from Desk on the same date."""

import csv
import statistics
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEALS = ROOT / "private" / "research" / "deals_new.csv"
DESK = ROOT / "private" / "values" / "computedesk.csv"
OUTPUT = ROOT / "private" / "results" / "deal_gap.txt"
SERIES = {"H100": "DESKH100", "H200": "DESKH200", "B200": "DESKB200", "B300": "DESKB300"}
MAX_GAP_DAYS = 3


def load_desk() -> dict[str, dict[date, float]]:
    """Desk daily values per series, skipping quoted rows."""
    values: dict[str, dict[date, float]] = {}
    with DESK.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if row["series"] not in SERIES.values():
                continue  # quoted rows carry month-only dates
            day = date.fromisoformat(row["date"])
            values.setdefault(row["series"], {})[day] = float(row["value"])
    return values


def nearest(series: dict[date, float], day: date) -> float | None:
    """Value on the closest day within MAX_GAP_DAYS, else None."""
    best = min(series, key=lambda other: abs((other - day).days))
    return series[best] if abs((best - day).days) <= MAX_GAP_DAYS else None


def main() -> None:
    """Write one line per priced deal with a single chip and the median ratio."""
    desk = load_desk()
    lines: list[str] = []
    ratios: list[float] = []
    with DEALS.open(newline="") as handle:
        for row in csv.DictReader(handle):
            series = SERIES.get(row["gpu"])
            rate = row["implied_usd_per_gpu_hour"].strip()
            if series is None or not rate:
                continue
            index = nearest(desk[series], date.fromisoformat(row["date"]))
            if index is None:
                lines.append(f"{row['date']} {row['seller']} {series}: no Desk value near date")
                continue
            ratio = float(rate) / index
            ratios.append(ratio)
            lines.append(
                f"{row['date']} {row['seller']} {series}: deal {float(rate):.2f} "
                f"desk {index:.2f} ratio {ratio:.2f}"
            )
    if ratios:
        lines.append(
            f"priced deals {len(ratios)}: median ratio {statistics.median(ratios):.2f}, "
            f"range {min(ratios):.2f}-{max(ratios):.2f}"
        )
    OUTPUT.write_text("\n".join(lines) + "\n")
    print(OUTPUT.read_text())


if __name__ == "__main__":
    main()
