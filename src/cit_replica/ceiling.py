"""How much of each index's daily movement is in the inputs we hold, at most (linear).

Every held price series and row count is a predictor of the published daily log change.
Ridge regression is scored out of fold on contiguous blocks, keeping the best penalty and
scaling, so the figure leans high. A placebo shifts the published changes in time and runs
the same search; a control checks that a planted signal is found. Only development dates
are read (Silicon Data and Desk to 2026-11-30, Ornn to 2026-11-26).
"""

import csv
import itertools
import logging
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from cit_replica import sd_data
from cit_replica.ornn_data import load_target

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
VALUES = ROOT / "private" / "values"
PRICES = ROOT / "private" / "raw" / "prices.csv"
FIRST = date(2025, 12, 15)
LAST = date(2026, 11, 30)
ORNN_LAST = date(2026, 11, 26)
PENALTIES = (0.1, 1.0, 10.0, 100.0)
FOLDS = 6
SHIFTS = 200

Daily = dict[date, float]


def load_series(gpu: str) -> dict[str, Daily]:
    """Mean price and row count per (source, provider, model, term) and day."""
    sums: dict[tuple[str, date], list[float]] = defaultdict(lambda: [0.0, 0.0])
    skipped = 0
    first, last = FIRST.isoformat(), LAST.isoformat()
    with PRICES.open(newline="") as handle:
        for row in csv.DictReader(handle):
            if not row["gpu_model"].startswith(gpu) or not first <= row["observed_date"] <= last:
                continue
            key = "/".join(row[k] for k in ("source", "provider", "gpu_model", "term"))
            if any(name in key.lower() for name in ("ornn", "ocpi", "silicondata", "computedesk")):
                raise ValueError(f"published index among inputs: {key}")
            try:
                day = date.fromisoformat(row["observed_date"])
                price = float(row["usd_per_gpu_hour"])
            except ValueError:
                skipped += 1
                continue
            if not 0.05 < price < 100:
                skipped += 1
                continue
            cell = sums[key, day]
            cell[0] += price
            cell[1] += 1
    LOG.info("%s inputs: %s unreadable or implausible rows skipped", gpu, skipped)
    out: dict[str, Daily] = defaultdict(dict)
    for (key, day), (total, count) in sums.items():
        out[key + "/price"][day] = total / count
        out[key + "/rows"][day] = count
    return dict(out)


def changes(series: Daily, pairs: list[tuple[date, date]]) -> np.ndarray:
    """Log change between each (earlier, later) pair; 0 where either day is missing."""
    return np.array([
        np.log(series[d] / series[p]) if d in series and p in series else 0.0
        for p, d in pairs
    ])


def publication_pairs(target: Daily) -> list[tuple[date, date]]:
    """Consecutive publication days at most four days apart (weekends and holidays)."""
    days = sorted(target)
    return [(p, d) for p, d in itertools.pairwise(days) if (d - p).days <= 4]


def matrix(inputs: dict[str, Daily], pairs: list[tuple[date, date]]) -> np.ndarray:
    """Changes over the same publication step and the day before it, for moving inputs."""
    one = timedelta(1)
    columns = []
    for series in inputs.values():
        for steps in (pairs, [(p - one, p) for p, _ in pairs]):
            column = changes(series, steps)
            if np.count_nonzero(column) >= 3:
                columns.append(np.clip(column, -0.5, 0.5))
    return np.array(columns).T


def smoothers(x: np.ndarray) -> list[tuple[list[np.ndarray], list[np.ndarray]]]:
    """For each scaling and penalty, the matrix that predicts each fold from the others."""
    n = len(x)
    folds = np.array_split(np.arange(n), FOLDS)
    out = []
    spread = x.std(axis=0)
    for scaled in (x, x / np.where(spread > 0, spread, 1.0)):
        gram = scaled @ scaled.T
        unit = float(np.trace(gram)) / n
        for penalty in PENALTIES:
            maps, tests = [], []
            for test in folds:
                # a day either side is dropped from training: its inputs overlap the lags
                train = np.setdiff1d(np.arange(n), np.arange(test[0] - 1, test[-1] + 2))
                inner = gram[np.ix_(train, train)] + penalty * unit * np.eye(len(train))
                full = np.zeros((len(test), n))
                full[:, train] = np.linalg.solve(inner, gram[np.ix_(train, test)]).T
                maps.append(full)
                tests.append(test)
            out.append((maps, tests))
    return out


def best_correlation(models: list, y: np.ndarray) -> float:
    best = -1.0
    for maps, tests in models:
        predicted = np.concatenate([m @ y for m in maps])
        actual = y[np.concatenate(tests)]
        if predicted.std() > 0:
            best = max(best, float(np.corrcoef(predicted, actual)[0, 1]))
    return best


def score(name: str, target: Daily, inputs: dict[str, Daily]) -> None:
    pairs = publication_pairs(target)
    y = np.clip(changes(target, pairs), -0.5, 0.5)
    x = matrix(inputs, pairs)
    models = smoothers(x)
    rng = np.random.default_rng(0)
    real = best_correlation(models, y)
    shifts = rng.choice(np.arange(10, len(y) - 10), size=min(SHIFTS, len(y) - 20), replace=False)
    placebo = np.array([best_correlation(models, np.roll(y, int(s))) for s in shifts])
    moving = np.flatnonzero((x != 0).sum(axis=0) >= len(y) // 5)
    planted = x[:, rng.choice(moving, size=min(5, len(moving)), replace=False)].mean(axis=1)
    noisy = planted + rng.normal(0, planted.std(), len(y))
    LOG.info(
        "%s: %s changes, %s inputs, found %+.2f, placebo 95th %+.2f, share of placebos at or above %.2f, "
        "planted signal (true correlation about 0.71) found %+.2f",
        name, len(y), x.shape[1], real, np.quantile(placebo, 0.95), float(np.mean(placebo >= real)),
        best_correlation(models, noisy),
    )


def desk_target(series: str) -> Daily:
    out: Daily = {}
    for name in ("literature.csv", "computedesk.csv"):
        with (VALUES / name).open(newline="") as handle:
            for row in csv.DictReader(line for line in handle if not line.startswith("#")):
                if row["series"] != series:
                    continue
                try:
                    day = date.fromisoformat(row["date"])
                    value = float(row["value"])
                except ValueError:
                    LOG.warning("unreadable %s row %s", series, row["date"])
                    continue
                if FIRST <= day <= LAST:
                    held = out.get(day)
                    # the publisher's file is cut to cents: keep a finer reading that agrees
                    if held is None or not 0 <= held - value < 0.01:
                        out[day] = value
    return out


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for gpu in ("H100", "A100", "H200", "B200"):
        inputs = load_series(gpu)
        for code, model in sd_data.SERIES.items():
            if model == gpu:
                score(code, sd_data.published(code, (FIRST, LAST), VALUES), inputs)
        if gpu != "A100":
            score(f"DESK{gpu}", desk_target(f"DESK{gpu}"), inputs)
        if gpu in ("H100", "B200"):
            truth: Daily = {}
            for copy, file in (("nov", "ornn.csv"), ("public", "ornn_public.csv")):
                truth.update(load_target(VALUES / file, f"ORNN{gpu}", copy, ORNN_LAST))
            score(f"ORNN{gpu}", {d: v for d, v in truth.items() if d >= FIRST}, inputs)


if __name__ == "__main__":
    main()
