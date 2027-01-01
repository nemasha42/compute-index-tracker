"""Daily offer scan. Use only snapshots available by the prediction date."""

import argparse
import hashlib
import json
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

from .ornn_data import Inputs, load_inputs, load_target
from .ornn_events import events, study
from .ornn_models import constant, fit, independent
from .ornn_score import (
    FRESH,
    START,
    VALID,
    VIEW,
    calendar,
    changes,
    error,
    identify,
    report,
)
from .ornn_vintage import DAY, Array

TARGET = Path("private/values/ornn.csv")
PUBLIC = TARGET.with_name("ornn_public.csv")
RAW = Path("private/raw/prices.csv")
REG = Path("private/derived/ornn/registry.jsonl")
LAGS = range(4)
ALPHAS = (0, 0.01, 0.025, 0.05, 0.1, 0.2, 0.25)


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def history_for(gpu: str, end: date = date.max) -> dict[date, float]:
    history = load_target(PUBLIC, "ORNN" + gpu, "public", end)
    # Preserve the November vintage on overlapping spent dates.
    history.update(load_target(TARGET, "ORNN" + gpu, "nov", min(end, FRESH - DAY)))
    return history


def pool(data: Inputs, gpu: str) -> Inputs:
    pooled: Inputs = {}
    for key, values in data.items():
        if key.endswith("/min"):
            fields = key.split("/")
            fields[2] = gpu
            series = pooled.setdefault("/".join(fields), {})
            for d, value in values.items():
                series[d] = min(value, series.get(d, value))
    return pooled


def eligible_inputs(inputs: Inputs) -> list[str]:
    parts = [calendar(START, VALID), calendar(VALID, VIEW)]
    names = []
    for key, v in sorted(inputs.items()):
        coverage = [sum(d in v for d in period) / len(period) for period in parts]
        if min(coverage) >= 0.9:
            names.append(key)
        else:
            print("dropped", key, coverage)
    return names


def fresh_inputs(data: Inputs, gpu: str, scope: str) -> Inputs:
    return pool(data, gpu) if scope == "historical" else data


def scan(gpu: str, inputs: Inputs, scope: str) -> None:
    independent(inputs)
    print(
        gpu,
        "nov",
        scope,
        "alpha, pooled/hourly cuts 16/0 not testable with daily snapshots",
    )
    parts = [calendar(START, VALID), calendar(VALID, VIEW), calendar(VIEW, FRESH)]
    fixed = events(inputs, gpu)
    target = history_for(gpu, FRESH - DAY)
    names = eligible_inputs(inputs)
    print("inputs", list(enumerate(names, 1)))
    lags = [0] if scope == "historical" else LAGS
    days = [
        d
        for period in parts
        for d in period
        if d in target
        and d - DAY in target
        and all(d - l * DAY in inputs[k] for k in names for l in lags)
    ]
    a = sum(d < VALID for d in days)
    b = sum(d < VIEW for d in days)
    if not names or min(a, b - a) == 0:
        raise ValueError("no common panel")
    y = np.array([target[d] for d in days[:b]])
    matrices = {
        l: np.array([[inputs[k][d - l * DAY] for k in names] for d in days])
        for l in lags
    }
    models = ["equal", "nnls", "ridge 0.1", "ridge 1", "ridge 10", "ridge 100"] + [
        f"single {i}" for i in range(len(names))
    ]
    if scope == "historical":
        matrices = {
            lag: np.column_stack((x, np.ones(len(x)))) for lag, x in matrices.items()
        }
        models = [
            "equal",
            "nnls",
            "centered 0.1",
            "centered 1",
            "centered 10",
            "centered 100",
            "constant",
        ] + models[6:]
    trials: list[tuple[float, int, str, Array]] = []
    for lag, x in matrices.items():
        for model in models:
            w = fit(x[:a], y[:a], model)
            trials.append((error(x[a:b] @ w, y[a:]), lag, model, w))
    _best, lag, model, w = min(trials, key=lambda row: row[0])
    x = matrices[lag]
    frozen = fit(x[:b], y, model)
    level = constant(y)
    record = json.dumps(
        {
            "utc": datetime.now(UTC).isoformat(),
            "hashes": [digest(TARGET), digest(PUBLIC), digest(RAW)],
            "copy": "nov",
            "gpu": gpu,
            "scope": scope,
            "inputs": names,
            "model": model,
            "grid": len(trials),
            "weights": frozen.tolist(),
            "lag": lag,
            "constant": level,
            "split": list(map(str, [START, VALID, VIEW, FRESH])),
        }
    )
    REG.parent.mkdir(parents=True, exist_ok=True)
    with REG.open("a") as f:
        print(record, file=f)
    print(
        gpu,
        "nov",
        model,
        "lag",
        lag,
        "stamp offset",
        -lag,
        "free incl lag",
        1
        + (1 if model.startswith("single") else 0 if model == "equal" else len(frozen)),
        "rank",
        np.linalg.matrix_rank(changes(days[:b], x[:b])),
        "tried",
        len(trials),
    )
    for part, left, right, coeff in [
        ("fit", 0, a, w),
        ("validation", a, b, w),
        ("viewed", b, len(days), frozen),
    ]:
        if left == right:
            print(part, "no common observations")
            continue
        report(part, days[left:right], target, x[left:right] @ coeff, level)
    validation = days[a:b]
    dy = changes(validation, y[a:])
    predictions = np.column_stack(
        [changes(validation, matrices[l][a:b] @ v) for _, l, _, v in trials]
    )
    centered = predictions - predictions.mean(0)
    norms = np.linalg.norm(centered, axis=0)
    normalized = centered[:, norms > 0] / norms[norms > 0]
    response = (dy - dy.mean()) / np.linalg.norm(dy - dy.mean())
    shifts = np.random.default_rng(123).integers(1, len(dy), 400)
    maxima = np.abs(np.array([np.roll(response, i) for i in shifts]) @ normalized).max(
        axis=1
    )
    print(
        "max absolute validation correlation",
        abs(response @ normalized).max(),
        "shift 95%",
        np.percentile(maxima, 95),
    )
    study(fixed, target, gpu)
    identify(
        np.array([s for s, l, m, v in trials]),
        np.array([[l, *v] for s, l, m, v in trials]),
    )
    # Only the frozen selection can be evaluated beyond the registry boundary.
    if record not in REG.read_text().splitlines():
        raise ValueError("unregistered model")
    history = history_for(gpu)
    later = sorted(d for d in history if d >= FRESH and d - DAY in history)
    if len(later) >= 60:
        future = load_inputs(RAW, gpu, FRESH - 3 * DAY, later[-1] + DAY)
        future = fresh_inputs(future, gpu, scope)
        eligible = [
            d for d in later if all(d - lag * DAY in future.get(k, {}) for k in names)
        ]
        if len(eligible) >= 60 and len(eligible) >= 0.9 * len(later):
            panel = np.array(
                [[future[k][d - lag * DAY] for k in names] for d in eligible]
            )
            if scope == "historical":
                panel = np.column_stack((panel, np.ones(len(panel))))
            report("fresh", eligible, history, panel @ frozen, level, record, REG)
        else:
            print("fresh insufficient coverage")
    else:
        print("fresh unavailable")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--gpu", choices=["H100", "B200"], required=True)
    parser.add_argument("--copy", choices=["nov"], default="nov")
    parser.add_argument("--all-variants", action="store_true")
    args = parser.parse_args()
    data = load_inputs(RAW, args.gpu, START - 3 * DAY, FRESH)
    if args.gpu == "H100" and not args.all_variants:
        data = {k: v for k, v in data.items() if k.split("/")[2] == "H100-SXM"}
    if args.all_variants:
        pooled = fresh_inputs(data, args.gpu, "historical")
        scan(args.gpu, pooled, "historical")
    scan(args.gpu, data, "separate variants" if args.all_variants else args.gpu)
