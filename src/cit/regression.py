from __future__ import annotations

import itertools
import json
import logging
import os
import uuid
from bisect import bisect_right
from collections import defaultdict
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import nnls  # type: ignore[import-untyped]

from .models import IndexValue, Price, run_time
from .registry import Index, Registry
from .series import IndexPoint, ProviderPoint, Series, index_series, provider_series
from .store import Ledger, Version

type Matrix = NDArray[np.float64]
type Result = dict[str, Any]
type Columns = dict[str, list[str]]

# Columns that differ by less than this share of the price level cannot be told apart, and a
# difference matrix this close to rank deficient does not pin the weights down.
INDISTINGUISHABLE = 0.002
# A "usable" verdict needs at least this share of the variance of the index's changes removed,
# over at least this many out-of-sample changes.
MIN_VARIANCE_REDUCTION = 0.5
MIN_CHANGES = 10
MIN_PREDICTIONS = 5
ROLLING_MEAN = 8


@dataclass(frozen=True)
class Panel:
    """Paired observations: one row per date, one price column per provider (NaN: missing)."""

    x: Matrix
    y: Matrix
    names: list[str]
    types: list[str]
    days: list[date]


@dataclass(frozen=True)
class Step:
    """One out-of-sample prediction: what was known before it, and the prices and value on it."""

    train: Panel
    values: dict[str, float]
    target: float
    day: date


@dataclass(frozen=True)
class Selection:
    """Providers chosen from one training window, and that window's complete rows."""

    providers: dict[str, Matrix]
    types: dict[str, str]
    moving: list[str]
    y: Matrix
    days: list[date]
    excluded: int


def _solve(x: Matrix, y: Matrix, total: float = 1.0) -> Matrix:
    """Non-negative least squares with the weights summing to `total`."""
    penalty = 1000 * np.max(np.abs(x))
    weights: Matrix = nnls(
        np.vstack((x, np.full(x.shape[1], penalty))), np.append(y, penalty * total)
    )[0]
    found = weights.sum()
    if not np.isfinite(found) or found <= 0:
        raise ValueError("Invalid weight sum")
    return weights * (total / found)


def _rms(errors: Matrix) -> float:
    return float(np.sqrt(np.mean(errors**2)))


def _select(panel: Panel) -> Selection:
    """Screen providers using this window only: coverage, complete rows, moving or static."""
    keep = np.isfinite(panel.x).sum(axis=0) * 5 >= 4 * len(panel.y)
    complete = (
        np.isfinite(panel.x[:, keep]).all(axis=1) if keep.any() else np.zeros(len(panel.y), bool)
    )
    providers = {panel.names[i]: panel.x[complete, i] for i in np.flatnonzero(keep)}
    return Selection(
        providers,
        {panel.names[i]: panel.types[i] for i in np.flatnonzero(keep)},
        [name for name, v in providers.items() if np.count_nonzero(np.diff(v)) >= 3],
        panel.y[complete],
        [d for d, ok in zip(panel.days, complete, strict=True) if ok],
        int(len(panel.names) - keep.sum()),
    )


def _columns(selection: Selection, kind: str) -> Columns:
    result: Columns = defaultdict(list)
    for name in selection.moving:
        result[selection.types[name] if kind == "by_type" else name].append(name)
    static = [name for name in selection.providers if name not in selection.moving]
    if static:
        result["static"] = static
    return dict(result)


def _matrix(selection: Selection, columns: Columns) -> Matrix:
    return np.column_stack(
        [
            np.mean([selection.providers[n] for n in members], axis=0)
            for members in columns.values()
        ]
    )


def _merge(selection: Selection, columns: Columns) -> tuple[Columns, list[str]]:
    """Combine columns whose prices are (near) identical; only their joint weight exists."""
    if not columns or not len(selection.y):
        return columns, []
    x = _matrix(selection, columns)
    tolerance = INDISTINGUISHABLE * float(np.mean(np.abs(x)))
    groups: list[list[int]] = []
    for i in range(x.shape[1]):
        for group in groups:
            if np.max(np.abs(x[:, i] - x[:, group[0]])) <= tolerance:
                group.append(i)
                break
        else:
            groups.append([i])
    labels = list(columns)
    merged = {
        "+".join(labels[i] for i in group): [n for i in group for n in columns[labels[i]]]
        for group in groups
    }
    return merged, ["+".join(labels[i] for i in group) for group in groups if len(group) > 1]


def _identified(x: Matrix) -> bool:
    """Whether weights summing to one are pinned down: full rank of the price differences."""
    n, k = x.shape
    if k == 1:
        return True
    if n < k - 1:
        return False
    differences = x[:, :-1] - x[:, [-1]]
    smallest = float(np.linalg.svd(differences, compute_uv=False).min())
    return bool(smallest / np.sqrt(n) > INDISTINGUISHABLE * float(np.mean(np.abs(x))))


def _feasible(x: Matrix, y: Matrix, weights: Matrix) -> list[tuple[float, float]]:
    """Range of each weight among solutions that fit about as well as the best one."""
    if x.shape[1] == 1:
        return [(1.0, 1.0)]
    limit = _rms(y - x @ weights) * 1.05 + 0.001

    def fits(i: int, value: float) -> bool:
        others = np.delete(x, i, axis=1)
        rest = y - value * x[:, i]
        if value >= 1:
            return _rms(rest) <= limit
        return _rms(rest - others @ _solve(others, rest, 1 - value)) <= limit

    def edge(i: int, end: float) -> float:
        if fits(i, end):
            return end
        inside, outside = float(weights[i]), end
        for _ in range(12):
            middle = (inside + outside) / 2
            if fits(i, middle):
                inside = middle
            else:
                outside = middle
        return inside

    return [(edge(i, 0.0), edge(i, 1.0)) for i in range(x.shape[1])]


def _walk(steps: Sequence[Step], kind: str) -> Result:
    """Out-of-sample errors. Selection, grouping and weights are redone for every window."""
    errors: list[tuple[float, float, float, float]] = []
    changes: list[tuple[float, float]] = []
    for step in steps:
        selection = _select(step.train)
        columns, _ = _merge(selection, _columns(selection, kind))
        if not columns or len(selection.y) < max(15, 4 * len(columns)):
            continue
        members = [name for group in columns.values() for name in group]
        if not all(np.isfinite(step.values.get(name, np.nan)) for name in members):
            continue
        weights = _solve(_matrix(selection, columns), selection.y)
        now = np.array([np.mean([step.values[n] for n in group]) for group in columns.values()])
        prediction = float(now @ weights)
        previous = float(step.train.y[-1])
        errors.append(
            (
                step.target - prediction,
                step.target - previous,
                step.target - float(np.mean(step.train.y[-ROLLING_MEAN:])),
                step.target - float(now.mean()),
            )
        )
        if (step.day - step.train.days[-1]).days <= 5:
            last = dict(zip(step.train.names, step.train.x[-1], strict=True))
            if all(np.isfinite(last[name]) for name in members):
                before = np.array([np.mean([last[n] for n in g]) for g in columns.values()])
                changes.append((step.target - previous, prediction - float(before @ weights)))
    table = np.array(errors).reshape(len(errors), 4)
    moves = np.array(changes).reshape(len(changes), 2)
    reduction = basket = None
    if len(moves) >= MIN_CHANGES:
        basket = float(moves[:, 1].std(ddof=1))
        variance = float(moves[:, 0].var(ddof=1))
        if variance > 1e-12:
            reduction = 1 - float((moves[:, 0] - moves[:, 1]).var(ddof=1)) / variance
    enough = len(errors) >= MIN_PREDICTIONS
    return {
        "n_predictions": len(errors),
        "rmse_out": _rms(table[:, 0]) if enough else None,
        "rmse_last": _rms(table[:, 1]) if enough else None,
        "rmse_mean": _rms(table[:, 2]) if enough else None,
        "rmse_equal": _rms(table[:, 3]) if enough else None,
        "n_changes": len(moves),
        "change_variance_reduction": reduction,
        "basket_change_sd": basket,
    }


def _reasons(metrics: Result) -> list[str]:
    """Why the fit cannot be trusted to track the index; empty means usable."""
    if metrics["rmse_out"] is None:
        return ["there are fewer than five predictions from what was known at the time"]
    reasons = []
    if metrics["rmse_out"] >= metrics["rmse_last"]:
        reasons.append("using the previous index value does at least as well")
    if metrics["rmse_out"] >= metrics["rmse_mean"]:
        reasons.append("a recent average of the index does at least as well")
    if metrics["n_changes"] < MIN_CHANGES:
        reasons.append("there are fewer than ten changes to test it on")
    elif metrics["basket_change_sd"] <= 1e-9:
        reasons.append("the fitted basket of prices does not move")
    elif (
        metrics["change_variance_reduction"] is None
        or metrics["change_variance_reduction"] < MIN_VARIANCE_REDUCTION
    ):
        reasons.append("it removes less than half of the variance of the index's changes")
    return reasons


def _model(
    kind: str, selection: Selection, realtime: Sequence[Step], retrospective: Sequence[Step]
) -> Result:
    columns, combined = _merge(selection, _columns(selection, kind))
    x, y, days = _matrix(selection, columns), selection.y, selection.days
    n, k = x.shape
    weights = _solve(x, y)
    residual = y - x @ weights
    changes = np.diff(residual)[
        np.diff(np.array(days, dtype="datetime64[D]")) <= np.timedelta64(5, "D")
    ]
    identified = _identified(x)
    shown: list[Result] = []
    reliability = "not_identified"
    if identified:
        rng = np.random.default_rng(20261228)
        samples = []
        for _ in range(500):
            starts = rng.integers(n - 3, size=(n + 3) // 4)
            rows = (starts[:, None] + np.arange(4)).ravel()[:n]
            samples.append(_solve(x[rows], y[rows]))
        low, high = np.percentile(samples, [5, 95], axis=0)
        feasible = _feasible(x, y, weights)
        shown = [
            {
                "name": name,
                "weight": float(weights[i]),
                "low": float(low[i]),
                "high": float(high[i]),
                "feasible_low": feasible[i][0],
                "feasible_high": feasible[i][1],
            }
            for i, name in enumerate(columns)
        ]
        wide = any(
            w["high"] - w["low"] > 0.5 or w["feasible_high"] - w["feasible_low"] > 0.5
            for w in shown
        )
        reliability = "unreliable" if wide else "reliable"
    metrics = _walk(realtime, kind)
    hindsight = _walk(retrospective, kind)
    reasons = _reasons(metrics)
    error = _rms(residual)
    return {
        "kind": kind,
        "k": k,
        "status": "weak" if reasons else "usable",
        "reasons": reasons,
        "weights_reliability": reliability,
        "weights": shown,
        "combined": combined,
        "unidentified": [] if identified else list(columns),
        "rmse_in": error,
        "rmse_in_pct": float(error / y.mean()) if y.mean() != 0 else None,
        "te_change": float(changes.std(ddof=1)) if len(changes) >= 10 else None,
        **metrics,
        "retrospective": {
            key: hindsight[key]
            for key in ("n_predictions", "rmse_out", "change_variance_reduction")
        },
    }


def _replay(panel: Panel) -> list[Step]:
    """Walk forward through one panel, assuming every row was known on its own date."""
    return [
        Step(
            Panel(panel.x[:t], panel.y[:t], panel.names, panel.types, panel.days[:t]),
            dict(zip(panel.names, map(float, panel.x[t]), strict=True)),
            float(panel.y[t]),
            panel.days[t],
        )
        for t in range(1, len(panel.y))
    ]


def fit(
    x: Matrix,
    y: Matrix,
    names: list[str],
    types: list[str],
    days: list[date],
    realtime: Callable[[], list[Step]] | None = None,
) -> Result:
    """Fit the panel as known now; judge reliability from `realtime` predictions.

    Without `realtime` the panel is taken to have been known row by row.
    """
    panel = Panel(x, y, names, types, days)
    selection = _select(panel)
    y, days = selection.y, selection.days
    grouped = _columns(selection, "by_type")
    n = len(y)
    needed = max(20, 5 * len(grouped))
    result: Result = {
        "n": n,
        "n_needed": needed,
        "first_date": days[0].isoformat() if days else None,
        "last_date": days[-1].isoformat() if days else None,
        "providers_excluded": selection.excluded,
        "headline": None,
        "models": [],
    }
    if len(panel.y) and not selection.providers:
        result["status"] = "insufficient_coverage"
    elif n < needed:
        result["status"] = "insufficient_data"
    elif not selection.moving or np.count_nonzero(np.diff(y)) < 5:
        result["status"] = "insufficient_movement"
    else:
        try:
            retrospective = _replay(panel)
            steps = retrospective if realtime is None else realtime()
            models = [
                _model(kind, selection, steps, retrospective)
                for kind in ("by_type", "by_provider")
                if n >= 5 * len(_merge(selection, _columns(selection, kind))[0])
            ]
        except (RuntimeError, ValueError, ArithmeticError, np.linalg.LinAlgError):
            logging.getLogger(__name__).exception("Regression solver failed for %s", names)
            result["status"] = "failed"
        else:
            if models:
                result.update(
                    mean_level=float(y.mean()),
                    models=models,
                    headline=models[0]["kind"],
                    status=models[0]["status"],
                )
            else:
                result["status"] = "insufficient_data"
    return result


def _describe(model: Result, level: float) -> str:
    body = ""
    if model["status"] == "weak":
        body += f"a fit exists but should not be relied on, because {model['reasons'][0]}."
    else:
        error = model["rmse_out"]
        pct = f" ({100 * error / level:.2f}% of its level)" if level else ""
        body += (
            "using only what was known at the time, public list prices follow this index to "
            f"within about ${error:.4f} per GPU-hour{pct} on dates not used for fitting, and "
            f"remove {model['change_variance_reduction']:.0%} of the variance of its changes "
            f"({model['n_predictions']} predictions)."
        )
    if model["unidentified"]:
        body += (
            " Individual weights cannot be told apart from these prices "
            f"({', '.join(model['unidentified'])}), so none are shown."
        )
    else:
        body += (
            " Fitted weights: "
            + ", ".join(
                f"{w['name']} {w['weight']:.1%} ({w['low']:.1%} to {w['high']:.1%})"
                for w in model["weights"]
            )
            + "."
        )
        if model["weights_reliability"] == "unreliable":
            body += " The split between these weights is not reliable."
        for name in model["combined"]:
            body += f" {name} have the same prices, so only their combined weight exists."
        for w in model["weights"]:
            if w["name"] == "static" and w["weight"] > 0:
                body += (
                    f" {w['weight']:.1%} falls on providers whose price did not move; "
                    "how it divides between them cannot be known."
                )
    past = model["retrospective"]
    if past["rmse_out"] is not None:
        body += (
            " Looking back with data as revised today (not a measure of real-time performance), "
            f"the typical error is ${past['rmse_out']:.4f} over {past['n_predictions']} dates."
        )
    return body


# How the publisher's inputs are worded, for every input type other than list prices.
BUILT_FROM = {
    "transactions": "This index is built from actual transactions",
    "mixed": "This index is built from a mix of data types",
    "undisclosed": "The publisher does not say what data this index is built from",
}


def _sentence(index: Index, result: Result, level: float) -> str:
    n, needed = result["n"], result["n_needed"]
    match result["status"]:
        case "insufficient_data":
            body = (
                f"too few observations to fit anything. We have {n}; at least {needed} are needed. "
                f"At two runs a week that is about {(needed - n + 1) // 2} more weeks."
            )
        case "insufficient_coverage":
            body = (
                f"no provider's prices cover enough of the index dates, so there are {n} paired "
                f"observations. Providers excluded for poor coverage: {result['providers_excluded']}."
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
        case "invalid_units":
            body = "some stored values are not in the index's unit, so nothing was fitted."
        case "failed":
            body = "the solver failed."
        case _:
            body = ""
    for model in result["models"]:
        if model["kind"] == "by_provider":
            body += " By provider, "
        body += _describe(model, level)
    if result["models"] and index.input_type != "list_prices":
        body += f" {BUILT_FROM[index.input_type]}, so any weights here describe a public stand-in, "
        body += "not the publisher's own weights."
    if index.region not in ("any", "global", "unknown") and index.fit_region == "any":
        body += f" The index covers {index.region.upper()}, but the fit uses all regions."
    return f"**{index.name}**: {body}"


def _panel(
    index: Index, runs: list[date], points: list[IndexPoint], prices: Series[ProviderPoint]
) -> tuple[list[date], Panel]:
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
    for d in calendar:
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
    return calendar, Panel(x, np.asarray(targets), list(columns), types, days)


def _end(day: date | None) -> datetime | None:
    return None if day is None else datetime.combine(day, time.max, UTC)


def price_views(
    versions: Sequence[Version[Price]], registry: Registry
) -> Callable[[date | None], Series[ProviderPoint]]:
    """Provider prices as known at the end of a day (None: as known now)."""

    @cache
    def view(day: date | None) -> Series[ProviderPoint]:
        return provider_series((v.row for v in versions if v.known_at(_end(day))), registry)

    return view


def analyse(
    index: Index,
    runs: list[date],
    values: Sequence[Version[IndexValue]],
    prices: Callable[[date | None], Series[ProviderPoint]],
) -> Result:
    result: Result = {
        "index_id": index.id,
        "input_type": index.input_type,
        "n": 0,
        "n_needed": 20,
        "first_date": None,
        "last_date": None,
        "providers_excluded": 0,
        "headline": None,
        "models": [],
    }
    level = 0.0
    own = [v for v in values if v.row.index_id == index.id]
    if index.source_id is None:
        result["status"] = "not_collected"
    elif index.unit != "usd_per_gpu_hour":
        result["status"] = "not_applicable"
    elif any(v.row.unit != index.unit for v in own if v.until is None):
        result["status"] = "invalid_units"
    else:

        @cache
        def view(day: date | None) -> tuple[list[date], Panel]:
            known = (
                v.row for v in own if v.known_at(_end(day)) and v.row.unit == index.unit
            )
            points = index_series(known).get(index.id, [])
            return _panel(
                index, [r for r in runs if day is None or r <= day], points, prices(day)
            )

        calendar, now = view(None)

        def realtime() -> list[Step]:
            steps = []
            for before, day in itertools.pairwise(calendar):
                _, then = view(day)
                if not then.days or then.days[-1] != day:
                    continue
                _, train = view(before)
                if train.days:
                    values_then = dict(zip(then.names, map(float, then.x[-1]), strict=True))
                    steps.append(Step(train, values_then, float(then.y[-1]), day))
            return steps

        result.update(fit(now.x, now.y, now.names, now.types, now.days, realtime))
        level = result.pop("mean_level", 0.0)
    result["sentence"] = _sentence(index, result, level)
    return result


def _identity(path: Path) -> tuple[int, int] | None:
    try:
        found = path.stat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    return found.st_dev, found.st_ino


def _folded(path: Path) -> Path:
    # The default macOS filesystem ignores case, so compare paths the same way.
    return Path(str(path.resolve()).casefold())


def check_outputs(ledger_root: Path, outputs: Sequence[Path]) -> None:
    """Refuse outputs that would write into the ledger or onto each other."""
    protected = [ledger_root, ledger_root.parent / ".staging"]
    folders = {found for p in protected if (found := _identity(p))}
    files = {
        found for p in protected for child in p.rglob("*") if (found := _identity(child))
    }
    for output in outputs:
        real = output.resolve()
        if (
            any(_folded(real).is_relative_to(_folded(p)) for p in protected)
            or any(_identity(p) in folders for p in (real, *real.parents))
            or _identity(real) in files
        ):
            raise ValueError(f"output {output} would write into the ledger")
    for i, first in enumerate(outputs):
        for second in outputs[i + 1 :]:
            found = _identity(first)
            if _folded(first) == _folded(second) or (found and found == _identity(second)):
                raise ValueError(f"outputs {first} and {second} are the same file")


def _replace_file(path: Path, data: bytes) -> None:
    real = path.resolve()
    real.parent.mkdir(parents=True, exist_ok=True)
    temporary = real.with_name(f".{real.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary.open("xb") as stream:
            stream.write(data)
        os.replace(temporary, real)
    finally:
        temporary.unlink(missing_ok=True)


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
        _replace_file(path, new)


def regress(ledger: Ledger, registry: Registry, report: Path | None, output: Path) -> None:
    check_outputs(ledger.root, [output] if report is None else [output, report])
    now = datetime.now(UTC)
    runs = ledger.collection_runs()
    days = sorted({run_time(r).date() for r in runs})
    values = list(ledger.versions(IndexValue))
    prices = price_views(list(ledger.versions(Price)), registry)
    indices = [analyse(idx, days, values, prices) for idx in registry.indices.values()]
    data = json.dumps(
        {"schema": 1, "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "indices": indices},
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
                "Typical error uses predictions by the headline model on dates not used for "
                "fitting, from what was known at the time. In-sample errors are optimistic."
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
    _replace_file(output, (data + "\n").encode())
