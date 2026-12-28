from __future__ import annotations

import json
import logging
from bisect import bisect_right
from collections import defaultdict
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import nnls  # type: ignore[import-untyped]

from .models import IndexValue, Price
from .registry import Index, Registry
from .series import IndexPoint, ProviderPoint, Series, index_series, provider_series
from .store import Ledger

type Matrix = NDArray[np.float64]
type Result = dict[str, Any]


def _solve(x: Matrix, y: Matrix) -> Matrix:
    penalty = 1000 * np.max(np.abs(x))
    weights: Matrix = nnls(np.vstack((x, np.full(x.shape[1], penalty))), np.append(y, penalty))[0]
    total = weights.sum()
    if not np.isfinite(total) or total <= 0:
        raise ValueError("Invalid weight sum")
    return weights / total


def _rms(errors: Matrix) -> float:
    return float(np.sqrt(np.mean(errors**2)))


def _model(kind: str, columns: dict[str, Matrix], y: Matrix, days: list[date]) -> Result:
    x = np.column_stack(list(columns.values()))
    n, k = x.shape
    weights = _solve(x, y)
    residual = y - x @ weights
    changes = np.diff(residual)[
        np.diff(np.array(days, dtype="datetime64[D]")) <= np.timedelta64(5, "D")
    ]
    start = max(15, 4 * k)
    errors = np.array([y[t] - x[t] @ _solve(x[:t], y[:t]) for t in range(start, n)])
    rng = np.random.default_rng(20261228)
    samples = []
    for _ in range(500):
        starts = rng.integers(n - 3, size=(n + 3) // 4)
        rows = (starts[:, None] + np.arange(4)).ravel()[:n]
        samples.append(_solve(x[rows], y[rows]))
    low, high = np.percentile(samples, [5, 95], axis=0)
    error = _rms(residual)
    return {
        "kind": kind,
        "k": k,
        "weights": [
            {
                "name": name,
                "weight": float(weights[i]),
                "low": float(low[i]),
                "high": float(high[i]),
            }
            for i, name in enumerate(columns)
        ],
        "rmse_in": error,
        "rmse_in_pct": float(error / y.mean()) if y.mean() != 0 else None,
        "te_change": float(changes.std(ddof=1)) if len(changes) >= 10 else None,
        "rmse_out": _rms(errors) if len(errors) >= 5 else None,
        "rmse_last": _rms(np.diff(y)[start - 1 :]),
        "rmse_equal": _rms(y[start:] - x[start:].mean(axis=1)),
    }


def _reason(model: Result) -> str:
    if model["rmse_out"] is None:
        return "there are fewer than five predictions"
    if model["rmse_out"] >= model["rmse_last"]:
        return "using the previous index value does at least as well"
    if any(w["high"] - w["low"] > 0.5 for w in model["weights"]):
        return "a weight range spans more than 50 percentage points"
    return ""


def fit(x: Matrix, y: Matrix, names: list[str], types: list[str], days: list[date]) -> Result:
    keep = np.isfinite(x).sum(axis=0) * 5 >= 4 * len(y)
    complete = np.isfinite(x[:, keep]).all(axis=1)
    x, y = x[complete], y[complete]
    days = [d for d, ok in zip(days, complete, strict=True) if ok]
    groups: dict[str, list[Matrix]] = defaultdict(list)
    providers: dict[str, Matrix] = {}
    for i in np.flatnonzero(keep):
        values = x[:, i]
        if np.count_nonzero(np.diff(values)) >= 3:
            providers[names[i]] = values
            groups[types[i]].append(values)
        else:
            groups["static"].append(values)
    grouped = {key: np.mean(values, axis=0) for key, values in groups.items()}
    moving = bool(providers)
    if "static" in grouped:
        providers["static"] = grouped["static"]
    n = len(y)
    needed = max(20, 5 * len(grouped))
    result: Result = {
        "n": n,
        "n_needed": needed,
        "first_date": days[0].isoformat() if days else None,
        "last_date": days[-1].isoformat() if days else None,
        "models": [],
    }
    if n < needed:
        result["status"] = "insufficient_data"
    elif not moving or np.count_nonzero(np.diff(y)) < 5:
        result["status"] = "insufficient_movement"
    else:
        try:
            models = [
                _model(kind, cols, y, days)
                for kind, cols in (("by_type", grouped), ("by_provider", providers))
                if n >= 5 * len(cols)
            ]
        except (RuntimeError, ValueError, ArithmeticError, np.linalg.LinAlgError):
            logging.getLogger(__name__).exception("Regression solver failed for %s", names)
            result["status"] = "failed"
        else:
            result.update(
                mean_level=float(y.mean()),
                models=models,
                status="weak" if _reason(models[0]) else "usable",
            )
    return result


def _sentence(index: Index, result: Result, level: float) -> str:
    n, needed = result["n"], result["n_needed"]
    match result["status"]:
        case "insufficient_data":
            body = (
                f"too few observations to fit anything. We have {n}; at least {needed} are needed. "
                f"At two runs a week that is about {(needed - n + 1) // 2} more weeks."
            )
        case "insufficient_movement":
            body = (
                f"{n} observations, but prices hardly moved, so no weights can be worked out. "
                "More time will help only if prices change."
            )
        case "not_collected":
            body = f"not collected. {index.not_collected_reason}"
        case "not_applicable":
            body = "the index is not quoted in USD per GPU-hour."
        case "failed":
            body = "the solver failed."
        case _:
            body = ""
    for model in result["models"]:
        if model["kind"] == "by_provider":
            body += " By provider, "
        reason = _reason(model)
        if reason:
            body += f"a fit exists but should not be relied on, because {reason}."
        else:
            error = model["rmse_out"]
            pct = f" ({100 * error / level:.2f}% of its level)" if level else ""
            body += (
                f"public list prices follow this index to within about ${error:.4f} per GPU-hour"
                f"{pct} on dates not used for fitting."
            )
        body += (
            " Fitted weights: "
            + ", ".join(
                f"{w['name']} {w['weight']:.1%} ({w['low']:.1%} to {w['high']:.1%})"
                for w in model["weights"]
            )
            + "."
        )
        for w in model["weights"]:
            if w["name"] == "static" and w["weight"] > 0:
                body += (
                    f" {w['weight']:.1%} falls on providers whose price did not move; "
                    "how it divides between them cannot be known."
                )
    if index.input_type != "list_prices":
        body += (
            f" This index is built from {index.input_type.replace('_', ' ')}, so these weights "
            "describe a public stand-in, not the publisher's own weights."
        )
    if index.region not in ("any", "global", "unknown") and index.fit_region == "any":
        body += f" The index covers {index.region.upper()}, but the fit uses all regions."
    return f"**{index.name}**: {body}"


def analyse(
    index: Index, runs: list[date], points: list[IndexPoint], prices: Series[ProviderPoint]
) -> Result:
    result: Result = {
        "index_id": index.id,
        "input_type": index.input_type,
        "n": 0,
        "n_needed": 20,
        "first_date": None,
        "last_date": None,
        "models": [],
    }
    level = 0.0
    if index.source_id is None:
        result["status"] = "not_collected"
    elif index.unit != "usd_per_gpu_hour":
        result["status"] = "not_applicable"
    else:
        columns = {
            p: values
            for (p, g, r, c), values in prices.items()
            if (g, r, c) == (index.gpu_family, index.fit_region, index.commitment_key)
        }
        dates = set(runs)
        for values in columns.values():
            dates.update(v.price_date for v in values if not runs or v.price_date < runs[0])
        calendar = sorted(dates)
        stamps = [point.as_of for point in points]
        days: list[date] = []
        targets: list[float] = []
        positions: list[int] = []
        for i, d in enumerate(calendar):
            j = bisect_right(stamps, d) - 1
            if (
                j < 0
                or (d - stamps[j]).days > index.max_age_days
                or (positions and j == positions[-1])
            ):
                continue
            if runs and stamps[j] < runs[0] and stamps[j] not in dates:
                continue
            positions.append(j)
            days.append(d)
            targets.append(float(points[j].value))
        x = np.full((len(days), len(columns)), np.nan)
        types = []
        for col, values in enumerate(columns.values()):
            types.append(values[-1].provider_type)
            observed = {v.price_date: float(v.value) for v in values}
            for row, d in enumerate(days):
                previous = calendar[bisect_right(calendar, d) - 2] if d != calendar[0] else None
                if d in observed:
                    x[row, col] = observed[d]
                elif previous is not None and (d - previous).days <= 5 and previous in observed:
                    x[row, col] = observed[previous]
        result.update(fit(x, np.asarray(targets), list(columns), types, days))
        level = result.pop("mean_level", 0.0)
    result["sentence"] = _sentence(index, result, level)
    return result


def update_report(path: Path, section: str) -> None:
    start, end = b"<!-- regression:start -->", b"<!-- regression:end -->"
    old = path.read_bytes() if path.exists() else b""
    if start not in old and end not in old:
        prefix = old + (b"\n\n" if old else b"") + start
        suffix = end + b"\n"
    elif old.count(start) == old.count(end) == 1 and old.index(start) < old.index(end):
        prefix = old[: old.index(start) + len(start)]
        suffix = old[old.index(end) :]
    else:
        raise ValueError("Expected one ordered pair of regression markers")
    new = prefix + b"\n" + section.encode() + b"\n" + suffix
    if new != old:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(new)


def regress(ledger: Ledger, registry: Registry, report: Path | None, output: Path) -> None:
    now = datetime.now(UTC)
    runs = ledger.run_ids()
    days = sorted({datetime.strptime(r, "%Y%m%dT%H%M%SZ").date() for r in runs})
    points = index_series(ledger.read(IndexValue))
    prices = provider_series(ledger.read(Price), registry)
    indices = [
        analyse(idx, days, points.get(idx.id, []), prices) for idx in registry.indices.values()
    ]
    data = json.dumps(
        {"generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "indices": indices},
        allow_nan=False,
        indent=2,
    )
    if report is not None:
        lines = [
            "## Can public prices reproduce each index?",
            "",
            (
                f"As of {now.date()}, {len(runs)} runs. "
                "Pre-launch index history requires matching historical prices, absent at launch. "
                "Typical error uses predictions by provider type on unseen dates. "
                "In-sample errors are optimistic."
            ),
            "",
            "| Index | Observations | Status | Typical error per GPU-hour |",
            "|---|---:|---|---:|",
        ]
        for row in indices:
            name = registry.indices[row["index_id"]].name.replace("|", r"\|")
            error = row["models"][0]["rmse_out"] if row["models"] else None
            label = f"${error:.4f}" if error is not None else "—"
            lines.append(f"| {name} | {row['n']} | {row['status'].replace('_', ' ')} | {label} |")
        lines.extend("\n" + row["sentence"] for row in indices)
        update_report(report, "\n".join(lines))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(data + "\n", encoding="utf-8")
