"""Task 05 preregistration: V1 list, V2 stocked average, V3 share-weighted
average, V4 matched list. Each raw and weekly adjusted. Last published baseline.
"""

from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pyarrow.parquet as pq  # type: ignore[import-untyped]

from cit_inputs.model import provider_name

from . import sd_data
from .sd_records import PROVIDERS

START = date(2026, 11, 19)
END = date(2026, 11, 30)
STOP = date(2026, 12, 28)
DAY = timedelta(days=1)
DEV = (START, END)
VARIANTS = ("V1", "V2", "V3", "V4")


class Offer(NamedTuple):
    day: date
    provider: str
    identity: str
    gpu: str
    count: int
    listed: float
    average: float | None
    share: float


def inputs(path: Path, gpu: str) -> list[Offer]:
    rows = pq.read_table(
        path,
        filters=[
            ("pricing", "=", "on_demand"),
            ("date", ">=", START),
            ("date", "<=", STOP),
        ],
    )
    offers = []
    for row in rows.to_pylist():
        provider = provider_name(row["provider_id"])
        if (
            provider in PROVIDERS["A"]
            and row["gpu_id"].startswith(gpu.lower() + "-")
            and row["list_price_per_hour"] is not None
        ):
            offers.append(
                Offer(
                    row["date"],
                    provider,
                    row["offer_id"],
                    row["gpu_id"],
                    row["gpu_count"],
                    row["list_price_per_hour"],
                    row["price_avg"],
                    row["in_stock_share"] if row["in_stock_share"] is not None else 0.0,
                )
            )
    return offers


def matched(rows: list[Offer], window: sd_data.Window) -> set[tuple[str, str]]:
    seen: dict[tuple[str, str], set[date]] = {}
    covered: set[date] = set()
    for r in rows:
        if window[0] <= r.day <= window[1]:
            covered.add(r.day)
            seen.setdefault((r.provider, r.identity), set()).add(r.day)
    # A day on which the source holds no record at all does not break a match.
    return {key for key, days in seen.items() if days == covered}


def adjustments(rows: list[Offer]) -> dict[Offer, float]:
    """Within-cell least squares, Monday refit with expanding history."""
    result = {}
    models = sorted({r.gpu for r in rows})
    if not models:
        return result
    features = np.array(
        [[float(r.gpu == m) for m in models[1:]] + [np.log2(r.count)] for r in rows]
    )
    data = np.column_stack((features, [r.listed for r in rows]))
    cells: dict[tuple[date, str], list[int]] = {}
    weeks: dict[date, list[int]] = {}
    for i, r in enumerate(rows):
        cells.setdefault((r.day, r.provider), []).append(i)
        weeks.setdefault(r.day - timedelta(days=r.day.weekday()), []).append(i)
    for indices in cells.values():
        data[indices] -= data[indices].mean(axis=0)
    history = np.zeros((data.shape[1], data.shape[1]))
    for monday, indices in sorted(weeks.items()):
        beta = np.linalg.lstsq(history[:-1, :-1], history[:-1, -1], rcond=None)[0]
        for i in indices:
            result[rows[i]] = float(-features[i] @ beta)
        history += data[indices].T @ data[indices]
    return result


def panel(
    rows: list[Offer], variant: str, window: sd_data.Window, offsets: dict[Offer, float]
) -> sd_data.Series:
    fixed = matched(rows, window) if variant == "V4" else set()
    totals: dict[date, dict[str, tuple[float, float]]] = {}
    for r in rows:
        if variant == "V4" and (r.provider, r.identity) not in fixed:
            continue
        price = r.listed
        if variant in ("V2", "V3"):
            if r.share <= 0 or r.average is None:
                continue
            price = r.average
        weight = r.share if variant == "V3" else 1.0
        group = totals.setdefault(r.day, {})
        amount, mass = group.get(r.provider, (0.0, 0.0))
        group[r.provider] = (
            amount + weight * (price + offsets.get(r, 0.0)),
            mass + weight,
        )
    last: dict[str, tuple[date, float]] = {}
    out = {}
    day = window[0]
    while day <= window[1]:
        for name, (amount, mass) in totals.get(day, {}).items():
            last[name] = day, amount / mass
        active = [p for seen, p in last.values() if (day - seen).days <= 30]
        if len(active) >= 5:
            out[day] = sum(active) / len(active)
        day += DAY
    return out


def leveled(replica: sd_data.Series, target: sd_data.Series) -> sd_data.Series:
    """Add the one constant that matches the mean published level on shared days."""
    shared = target.keys() & replica.keys()
    if not shared:
        return {}
    offset = float(np.mean([target[d] - replica[d] for d in shared]))
    return {d: p + offset for d, p in replica.items()}


def changes(series: sd_data.Series, days: list[date]) -> np.ndarray:
    return np.array(
        [np.log(series[d] / series[d - DAY]) for d in days if d - DAY in series]
    )


def correlation(x: np.ndarray, y: np.ndarray) -> str:
    if len(x) < 2 or not np.ptp(x) or not np.ptp(y):
        return "undefined"
    rng = np.random.default_rng(5)
    starts = rng.integers(len(x) - 1, size=(5000, (len(x) + 1) // 2))
    ids = (starts[:, :, None] + np.arange(2)).reshape(5000, -1)[:, : len(x)]
    a, b = x[ids], y[ids]
    valid = (np.ptp(a, axis=1) > 0) & (np.ptp(b, axis=1) > 0)
    a, b = a[valid], b[valid]
    a -= a.mean(axis=1, keepdims=True)
    b -= b.mean(axis=1, keepdims=True)
    ratios = (a * b).sum(axis=1) / np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
    lo, hi = np.quantile(ratios, [0.025, 0.975])
    return f"{np.corrcoef(x, y)[0, 1]:.3f} [{lo:.3f}, {hi:.3f}]"


def main() -> None:
    path = max(Path("private/raw/hf_united_compute").glob("daily_prices_*.parquet"))
    lines = [
        "# Task 05 – Silicon Data offers",
        path.name,
        "11 daily changes cannot establish anything by themselves. Development only, Nov 19–30 2026.",
        "Group A has no records Nov 19; V4 matches over the days that have records. Dashes indicate unavailable metrics. V1 list, V2 stocked average, V3 stock-share weighted average, V4 fixed list IDs (compare V1 for composition).",
        "Weekly Monday adjustment removes hardware indicators and log2 GPU count effects from prior provider-day demeaned list prices. Zero until history exists.",
        "One additive level constant per series and variant, fitted on the window itself (in-sample). Held baseline uses previous publication. Paired moving blocks of two changes, 5000 draws, 95% percentiles excluding constant samples.",
        "Input-only statistics use consecutive absolute log moves including zeros through Dec 28, before level fitting. V4 rematches across that full window independently.",
        "",
        "|Series|Variant|Days|Changes|Relative RMSE|Pearson [95%]|Input pairs|Moved|Median absolute|",
        "|---|---|---:|---:|---:|---|---:|---:|---:|",
    ]
    for name, gpu in sd_data.SERIES.items():
        rows = inputs(path, gpu)
        adjusted = adjustments(rows)
        target = sd_data.published(name, DEV)
        for variant in (*VARIANTS, "Held"):
            for offsets in [{}, adjusted] if variant != "Held" else [{}]:
                label = variant + (" adjusted" if offsets else "")
                movement = "—|—|—"
                if variant == "Held":
                    pred = dict(
                        zip(
                            sorted(target)[1:],
                            [target[d] for d in sorted(target)[:-1]],
                            strict=True,
                        )
                    )
                else:
                    pred = leveled(panel(rows, variant, DEV, offsets), target)
                    full = panel(rows, variant, (START, STOP), offsets)
                    moves = abs(changes(full, sorted(full)))
                    if len(moves):
                        movement = f"{len(moves)}|{np.mean(moves > 1e-12):.2%}|{np.median(moves):.4%}"
                days = sorted(target.keys() & pred.keys())
                common = {d: pred[d] for d in days}
                x = changes(common, days)
                y = changes({d: target[d] for d in days}, days)
                error = (
                    np.sqrt(np.mean([(pred[d] / target[d] - 1) ** 2 for d in days]))
                    if days
                    else np.nan
                )
                lines.append(
                    f"|{name}|{label}|{len(days)}|{len(x)}|{format(error, '.3%') if days else '—'}|{correlation(x, y)}|{movement}|"
                )
    Path("private/results/task05.md").write_text(
        "\n\n".join(lines[:7]) + "\n" + "\n".join(lines[7:]) + "\n"
    )


if __name__ == "__main__":
    main()
