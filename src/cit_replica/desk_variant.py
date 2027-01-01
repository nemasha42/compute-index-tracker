"""E33: test a secondhand variant-conversion formula on the Compute Desk H100 replica.

A price of a variant is divided by (TFLOPS ratio)^0.7 x (memory ratio)^0.3 against
H100 SXM5 80GB. Figures are NVIDIA's FP16 Tensor Core values (with sparsity) and
memory per card. Unlabelled and SXM offers enter unchanged.
"""

import datetime as dt
from pathlib import Path

import numpy as np

from cit_replica.desk_chain import (
    four_decimals,
    invert_smoothing,
    publication_days,
    read_values,
)
from cit_replica.desk_diagnostics import VALUES
from cit_replica.desk_replica import (
    estimate,
    load_rows,
    panel,
    predict,
)

SPECS = {"SXM": (1979.0, 80.0), "PCIE": (1513.0, 80.0), "NVL": (1671.0, 94.0)}


def conversion(variant: str) -> float:
    """Multiplier that turns a variant's price into an SXM-equivalent price."""
    flops, memory = SPECS[variant]
    base_flops, base_memory = SPECS["SXM"]
    return 1 / ((flops / base_flops) ** 0.7 * (memory / base_memory) ** 0.3)


def converted_rows(rows: list, factors: dict[str, float]) -> list:
    """Apply fixed factors and hide the variant label so nothing further is fitted."""
    output = []
    for day, vendor, model, source, price in rows:
        variant = model.partition("-")[2]
        output.append((day, vendor, "H100", source, price * factors.get(variant, 1.0)))
    return output


def main() -> None:
    levels = read_values(VALUES / "literature.csv")["DESKH100"]
    data = four_decimals(
        {d: v for d, v in levels.items() if d < dt.date(2026, 12, 1)}, "DESKH100"
    )
    calendar = publication_days(data.dates)
    dates = np.array(list(map(str, calendar)))
    known = dict(zip(data.dates, data.values))
    values = np.array([known.get(d, np.nan) for d in calendar])
    first = dates.tolist().index("2025-09-03")
    days = dates[first + 1 :]
    y = values[first:]
    seed = (y[0], invert_smoothing(values[first - 1 : first + 1])[0])
    start, end = np.searchsorted(days, ["2025-10-01", "2026-08-01"]).tolist()
    target = invert_smoothing(y[: end + 1])
    rows = load_rows()["H100"]
    cases = {
        "none (all 1.0)": converted_rows(rows, {}),
        "formula": converted_rows(
            rows, {v: conversion(v) for v in ("PCIE", "NVL", "SXM")}
        ),
        "fitted": rows,
    }
    lines = [
        f"PCIE factor {conversion('PCIE'):.3f}, NVL factor {conversion('NVL'):.3f}"
    ]
    lines.append("weights, factors: fit-period error, later error, later change corr")
    for equal, weights in ((True, "equal"), (False, "free")):
        for name, case in cases.items():
            quotes, _, variants = panel(case, days.tolist(), days[end - 1])
            params, _ = estimate(quotes[:end], target, seed, start, equal)
            model = predict(quotes, params, seed, len(variants))[0]
            actual = y[1:]
            scores = []
            for a, b in ((start, end), (end, len(days))):
                error = model[a:b] / actual[a:b] - 1
                scores.append(float(np.sqrt(np.nanmean(error**2))))
            pair = np.column_stack((model[end:], actual[end:]))
            changes = np.diff(np.log(pair), axis=0)
            changes = changes[np.isfinite(changes).all(1)]
            corr = float(np.corrcoef(changes.T)[0, 1])
            lines.append(
                f"{weights}, {name}: {scores[0]:.4f}, {scores[1]:.4f}, {corr:.3f}"
            )
    text = "\n".join(lines)
    print(text)
    Path("private/results/desk_variant.txt").write_text(text + "\n")


if __name__ == "__main__":
    main()
