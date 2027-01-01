"""Run the free Desk model. Published observations enter only the seed and scoring."""

import argparse
import csv
import datetime as dt
import hashlib
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO, cast

import numpy as np
from scipy.optimize import least_squares

from .desk_chain import (
    SERIES,
    apply_chain,
    cut_to_cents,
    four_decimals,
    invert_smoothing,
    publication_days,
    read_values,
)
from .desk_diagnostics import RAW_PRICES, VALUES
from .desk_legs import HYPERSCALERS, MARKETPLACES, capped


@dataclass(frozen=True)
class Config:
    code: str
    equal: bool
    limit: int | None = None


class Quotes(np.ndarray):
    ages: np.ndarray
    groups: dict

    def __array_finalize__(self, parent: np.ndarray | None) -> None:
        self.groups = getattr(parent, "groups", {})


def converted(x: np.ndarray, factors: np.ndarray) -> np.ndarray:
    prices = np.nansum(np.asarray(x) * factors, axis=2)
    for indices, values, columns in getattr(x, "groups", {}).values():
        i, j = indices
        valid = i < len(x)
        prices[i[valid], j[valid]] = np.median(values * factors[columns])
    return prices


def predict(
    x: np.ndarray, params: np.ndarray, seed: tuple[float, float], variants: int = 0
) -> tuple[np.ndarray, np.ndarray]:
    n = x.shape[1]
    factors = np.r_[1.0, params[n + 1 : n + 1 + variants]]
    prices = converted(x, factors) if x.ndim == 3 else x
    live = np.isfinite(x)
    if x.ndim == 3:
        live = live.any(2)
    weights = capped(np.where(live, params[:n], -1))
    blend = (weights * np.nan_to_num(prices)).sum(1) * params[n]
    return apply_chain(blend, *seed)


def fit(
    x: np.ndarray,
    target: np.ndarray,
    seed: tuple[float, float],
    start: int,
    equal: bool = False,
    starts: int = 1,
) -> tuple[np.ndarray, np.ndarray]:
    n = x.shape[1]
    m = x.shape[2] - 1 if x.ndim == 3 else 0
    rng = np.random.default_rng(42)

    def unpack(z: np.ndarray) -> np.ndarray:
        weights = np.ones(n) / n if equal else capped(z[:n])
        return np.r_[weights, z[n:]]

    valid_target = np.isfinite(target[start:])

    def residual(z: np.ndarray) -> np.ndarray:
        return (predict(x, unpack(z), seed, m)[1][start:] - target[start:])[
            valid_target
        ]

    candidates: list[tuple[float, np.ndarray]] = []
    if starts > 1:
        # Evolve every start independently, using only fit-period capped residuals.
        live = np.isfinite(x[:, :, 0])
        masks, ids = np.unique(live, axis=0, return_inverse=True)
        prices = np.nan_to_num(np.asarray(x))

        def loss(batch: np.ndarray) -> np.ndarray:
            weights = capped(np.where(masks[:, None, :], batch[None, :, :n], -1))
            blend = np.zeros((len(batch), len(x)))
            for j in range(m + 1):
                factor = 1 if j == 0 else batch[:, n + j, None]
                for i, mask in enumerate(masks):
                    idx = ids == i
                    blend[:, idx] += factor * np.einsum(
                        "bv,tv->bt", weights[i], prices[idx, :, j]
                    )
            for indices, values, columns in getattr(x, "groups", {}).values():
                days, vendors = indices
                valid = days < len(x)
                days, vendors = days[valid], vendors[valid]
                factors = np.column_stack((np.ones(len(batch)), batch[:, n + 1 :]))
                median = np.median(values * factors[:, columns], axis=1)
                for day, vendor in zip(days, vendors):
                    blend[:, day] += weights[ids[day], :, vendor] * (
                        median - factors @ prices[day, vendor]
                    )
            blend *= batch[:, n, None]
            prev = np.full(len(batch), seed[1])
            for day in blend.T:
                prev = np.clip(day, 0.9 * prev, 1.1 * prev)
                day[:] = prev
            return np.linalg.norm(
                (blend[:, start:] - target[start:])[:, valid_target], axis=1
            )

        batch = np.column_stack(
            (
                capped(rng.dirichlet(np.ones(n), starts)),
                rng.uniform(0.4, 1, starts),
                rng.uniform(0.5, 2, (starts, m)),
            )
        )
        scores = loss(batch)
        for step in np.geomspace(0.08, 0.0005, 80):
            trial = np.clip(batch + rng.normal(0, step, batch.shape), 0, 1.5)
            trial[:, :n] = capped(trial[:, :n])
            trial[:, n + 1 :] = np.clip(trial[:, n + 1 :], 0.5, 2)
            errors = loss(trial)
            improved = errors < scores
            scores[improved] = errors[improved]
            batch[improved] = trial[improved]
        candidates.extend(zip(scores, batch))
    for i in range(1):
        initial = (
            min(candidates, key=lambda pair: pair[0])[1]
            if candidates
            else np.r_[np.ones(n) / n, 0.8, np.ones(m)]
        )
        result = least_squares(
            residual,
            initial,
            bounds=(
                np.r_[np.zeros(n), 0.01, np.full(m, 0.5)],
                np.r_[np.ones(n), 1.5, np.full(m, 2.0)],
            ),
            max_nfev=100,
        )
        candidates.append((np.linalg.norm(result.fun), unpack(result.x)))
    candidates.sort(key=lambda pair: pair[0])
    best = candidates[0][1]
    near = [p for loss, p in candidates if loss <= 1.05 * candidates[0][0] + 1e-10]
    for scale in (0.01, 0.05, 0.15) if starts > 1 else ():
        for p in rng.normal(best, scale, (500, len(best))):
            p = np.clip(p, 0, 1.5)
            p[n + 1 :] = np.clip(p[n + 1 :], 0.5, 2)
            p = unpack(p)
            if np.linalg.norm(residual(p)) <= 1.05 * candidates[0][0] + 1e-10:
                near.append(p)
    return best, np.array(near)


def load_rows() -> dict[str, list[tuple[str, str, str, str, float]]]:
    rows = defaultdict(list)
    with RAW_PRICES.open() as handle:
        for d, v, model, _, region, term, price, _, source, _ in list_reader(handle):
            family = model.split("-")[0].removeprefix("G")
            if (
                family not in ("H100", "H200", "B200", "B300")
                or term != "on_demand"
                or v in HYPERSCALERS | MARKETPLACES | {"hyperbolic"}
            ):
                continue
            if region not in ("US", "", "us") and not region.startswith("us-"):
                continue
            try:
                value = float(price)
            except ValueError as error:
                raise ValueError(f"bad price {v} {d}") from error
            if value > 0 and np.isfinite(value):
                # Usable from the next day: a snapshot dated the same day may be read
                # after the 16:30 New York assessment.
                usable = str(dt.date.fromisoformat(d) + dt.timedelta(1))
                rows[family].append((usable, v, model, source, value))
    return rows


def list_reader(handle: TextIO) -> Iterator[list[str]]:
    reader = csv.reader(handle)
    next(reader)
    return reader


def panel(
    rows: list, days: list[str], end: str, limit: int | None = None
) -> tuple[Quotes, list[str], list[str]]:
    history: dict[tuple[str, str], dict[str, list[tuple[str, float]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for d, v, m, s, p in rows:
        history[v, s][d].append((m, p))
    chosen: dict[str, tuple[int, str]] = {}
    for key, data in history.items():
        v, s = key
        count = sum(d <= end for d in data)
        if count and (v not in chosen or (count, s) > chosen[v]):
            chosen[v] = (count, s)
    vendors = sorted(chosen)
    snapshots = []
    variants: dict[str, set[str]] = defaultdict(set)
    ages = np.full((len(days), len(vendors)), np.nan)
    for column, v in enumerate(vendors):
        data = history[v, chosen[v][1]]
        dates = sorted(data)
        vendor = []
        for row, day in enumerate(days):
            j = int(np.searchsorted(dates, day, side="right")) - 1
            quotes = data[dates[j]] if j >= 0 else []
            if quotes:
                age = (
                    dt.date.fromisoformat(day) - dt.date.fromisoformat(dates[j])
                ).days
                if limit is not None and age > limit:
                    quotes = []
                else:
                    ages[row, column] = age
            vendor.append(quotes)
            for model, _ in quotes:
                if day <= end and (
                    "NVL" in model or "PCIE" in model or model.startswith("G")
                ):
                    variants[model].add(day)
        snapshots.append(vendor)
    models = [m for m, dates in variants.items() if len(dates) >= 20]
    x = np.full((len(days), len(vendors), len(models) + 1), np.nan)
    x = cast(Quotes, x.view(Quotes))
    mixed: dict[tuple[tuple[str, float], ...], list[tuple[int, int]]] = defaultdict(
        list
    )
    for j, vendor in enumerate(snapshots):
        for i, quotes in enumerate(vendor):
            if quotes:
                if len({model for model, _ in quotes}) > 1:
                    mixed[tuple(sorted(quotes))].append((i, j))
                x[i, j] = 0
                ordered = sorted(quotes, key=lambda item: item[1])
                for pos in ((len(ordered) - 1) // 2, len(ordered) // 2):
                    model, price = ordered[pos]
                    x[i, j, models.index(model) + 1 if model in models else 0] += (
                        price / 2
                    )
    for combination, positions in mixed.items():
        x.groups[combination] = (
            np.array(positions).T,
            np.array([price for _, price in combination]),
            np.array(
                [
                    models.index(model) + 1 if model in models else 0
                    for model, _ in combination
                ]
            ),
        )
    x.ages = ages
    return x, vendors, models


def metrics(actual: np.ndarray, model: np.ndarray) -> dict:
    rng = np.random.default_rng(20261229)

    def resample(values: np.ndarray) -> np.ndarray:
        n = len(values)
        width = min(10, n)
        starts = rng.integers(0, n - width + 1, (2000, (n + width - 1) // width, 1))
        indices = (starts + np.arange(width)).reshape(2000, -1)[:, :n]
        return values[indices]

    output: dict[str, float | list[float] | None] = {}
    for label, y, z in zip(("P", "C"), actual.T, model.T):
        errors = (z / y - 1) ** 2
        levels = np.column_stack((y, z))
        changes = np.diff(np.log(levels), axis=0)
        changes = changes[np.isfinite(changes).all(1)]
        errors = errors[np.isfinite(errors)]
        if not len(errors):
            output.update(
                {
                    key: None
                    for key in (label, label + "_95", "d" + label, "d" + label + "_95")
                }
            )
            continue

        def corr(data: np.ndarray) -> np.ndarray:
            centered = data - data.mean(axis=-2, keepdims=True)
            with np.errstate(invalid="ignore", divide="ignore"):
                return centered.prod(-1).sum(-1) / np.sqrt(
                    (centered**2).sum(-2).prod(-1)
                )

        # Resample paired daily changes directly, avoiding artificial block boundaries.
        correlation = corr(changes) if len(changes) >= 2 else np.nan
        draws_corr = corr(resample(changes)) if len(changes) >= 2 else np.array([])
        for key, value, draws in [
            (label, np.sqrt(errors.mean()), np.sqrt(resample(errors).mean(1))),
            ("d" + label, correlation, draws_corr),
        ]:
            valid = draws[np.isfinite(draws)]
            output[key] = round(float(value), 6) if np.isfinite(value) else None
            output[key + "_95"] = (
                np.quantile(valid, [0.025, 0.975]).round(6).tolist()
                if len(valid)
                else None
            )
    return output


def estimate(
    x: np.ndarray,
    target: np.ndarray,
    seed: tuple[float, float],
    start: int,
    equal: bool,
) -> tuple[np.ndarray, np.ndarray]:
    return fit(x, target, seed, start, equal, 1 if equal else 500)


def select(
    rows: list,
    days: np.ndarray,
    target: np.ndarray,
    seed: tuple[float, float],
    start: int,
) -> tuple[list[Config], dict[str, list[float]], str]:
    end = len(days)
    folds = np.array_split(np.arange(start, end), 5)
    configs = [Config("U2b-U7a-U9?", True), Config("U2b-U7c-U9?", False)]
    configs += [Config(c.code + "-30d", c.equal, 30) for c in configs]
    validation: dict[str, list[float]] = {}
    for config in configs:
        scores: list[float] = []
        for block in folds[1:]:
            stop = block[0]
            fold, _, variants = panel(
                rows, days[: block[-1] + 1].tolist(), days[stop - 1], config.limit
            )
            if (np.isfinite(fold[:, :, 0]).sum(1) < 3).any():
                break
            p, _ = estimate(fold[:stop], target[:stop], seed, start, config.equal)
            c = predict(fold, p, seed, len(variants))[1]
            scores.append(float(np.nanmean((c[block] / target[block] - 1) ** 2)))
        if len(scores) == len(folds) - 1 and np.isfinite(scores).all():
            validation[config.code] = np.sqrt(scores).tolist()
    if not validation:
        raise ValueError("no configuration covered all folds")
    winner = min(validation, key=lambda code: np.mean(np.square(validation[code])))
    return configs, validation, winner


def run(name: str, rows: list, metadata: dict) -> list[dict]:
    family = name[4:]
    levels = read_values(VALUES / "literature.csv")[name]
    data = four_decimals(
        {d: v for d, v in levels.items() if d < dt.date(2026, 12, 1)}, name
    )
    # Keep model steps on missing publication dates, leaving their targets unknown.
    calendar = publication_days(data.dates)
    dates = np.array(list(map(str, calendar)))
    levels = dict(zip(data.dates, data.values))
    values = np.array([levels.get(d, np.nan) for d in calendar])
    first = dates.tolist().index("2025-09-03")
    days = dates[first + 1 :]
    y = values[first:]
    seed = (y[0], invert_smoothing(values[first - 1 : first + 1])[0])
    start, end = np.searchsorted(days, ["2025-10-01", "2026-08-01"]).tolist()
    target = invert_smoothing(y[: end + 1])
    configs, validation, winner = select(rows, days[:end], target, seed, start)
    fitted = {}
    panels: dict[str, tuple[Quotes, list[str], list[str]]] = {}
    for config in configs:
        if config.code not in validation:
            continue
        quotes, suppliers, variants = panel(
            rows, days.tolist(), days[end - 1], config.limit
        )
        if (np.isfinite(quotes[:end, :, 0]).sum(1) < 3).any():
            if config.code == winner:
                raise ValueError(f"insufficient coverage for selected {winner}")
            continue
        panels[config.code] = quotes, suppliers, variants
        fitted[config.code] = estimate(quotes[:end], target, seed, start, config.equal)
    x, vendors, models = panels[configs[0].code]
    plain = np.nanmean(
        np.where(np.isfinite(x[:, :, 0]), np.nansum(np.asarray(x), 2), np.nan), 1
    )

    def scale_loss(scale: np.ndarray) -> np.ndarray:
        return (apply_chain(plain[:end] * scale[0], *seed)[1][start:] - target[start:])[
            np.isfinite(target[start:])
        ]

    scale = least_squares(scale_loss, [0.8], bounds=(0, np.inf)).x[0]
    baseline = apply_chain(plain * scale, *seed)[0]
    output = []
    periods = [("2026-08-01", "2026-12-01")]
    if family == "H100":
        periods += list(
            zip(
                ["2026-08-01", "2026-10-13", "2026-11-03"],
                ["2026-10-13", "2026-11-03", "2026-12-01"],
            )
        )
    with Path("EXPERIMENTS.md").open("a") as log:
        print(
            f"\n{dt.datetime.now(dt.UTC).isoformat()} Desk Track 1 opening {name} {list(validation)} selected {winner}, including all version slices. Inputs {metadata}",
            file=log,
        )
    actual = np.column_stack((y[1:], invert_smoothing(y)))
    for config in configs:
        if config.code not in fitted:
            continue
        x, vendors, models = panels[config.code]
        prices = np.nansum(np.asarray(x[start:end]), 2)
        changes = np.diff(prices, axis=0)
        rank = int(np.linalg.matrix_rank(changes))
        condition = np.linalg.cond(changes) if rank == len(vendors) else np.inf
        params, near = fitted[config.code]
        distinct: list[np.ndarray] = []
        for candidate in near:
            if all(
                np.max(abs(candidate[: len(vendors)] - other[: len(vendors)])) > 0.05
                for other in distinct
            ):
                distinct.append(candidate)
        names = vendors + ["effective_scale"] + models
        bounds = np.r_[np.full(len(vendors), 0.4), 1.49, np.full(len(models), 1.5)]
        unknown = [
            key
            for key, width, limit in zip(names, np.ptp(near, 0), bounds)
            if width > limit / 2
        ]
        ranges = dict(zip(names, np.stack([near.min(0), near.max(0)], 1).tolist()))
        model = np.column_stack(predict(x, params, seed, len(models)))
        # A broken input chain cannot be restarted from the scoring history.
        missing = np.flatnonzero(np.isfinite(x[:, :, 0]).sum(1) < 3)
        if len(missing):
            model[missing[0] :] = np.nan
        for a, b in periods:
            i, j = np.searchsorted(days, [a, b])

            def rmse(z: np.ndarray, reference: np.ndarray = actual[i:j, 0]) -> float:
                return round(float(np.sqrt(np.nanmean((z / reference - 1) ** 2))), 6)

            output.append(
                dict(
                    track=1,
                    index=family,
                    hypothesis=config.code,
                    selected=config.code == winner,
                    period=a + "/" + days[j - 1],
                    days=int(np.isfinite(actual[i:j, 0] * model[i:j, 0]).sum()),
                    max_age_days=int(np.nanmax(x.ages[i:j])),
                    over_week=float(
                        np.nanmean(x.ages[i:j][np.isfinite(x.ages[i:j])] > 7)
                    ),
                    age_limit=config.limit,
                    **metrics(actual[i:j], model[i:j]),
                    B0_one_step=rmse(y[i:j]),
                    B1=rmse(np.full(j - i, y[i])),
                    B2=rmse(baseline[i:j]),
                    equal_sets=len(distinct),
                    not_identified=unknown + ["discount", "wT/L", "U9"],
                    ranges=ranges,
                    rank=rank,
                    condition=condition,
                    validation=validation[config.code],
                    inputs=metadata,
                )
            )
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--track", type=int, choices=[1, 2], required=True)
    args = parser.parse_args()
    feed = read_values(VALUES / "computedesk.csv")
    for name in SERIES:
        series = cut_to_cents(feed.get(name, {}), name)
        count = sum(d >= dt.date(2027, 2, 1) for d in series.dates)
        print(name, "Track 2", count, "/40 not yet testable; P ±0.005 C ±0.02834")
    if args.track == 2:
        return
    metadata = {}
    for path in (RAW_PRICES, VALUES / "literature.csv"):
        with path.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
            handle.seek(0)
            metadata[str(path)] = [digest, sum(1 for line in handle) - 1]
    rows = load_rows()
    directory = Path("private/results")
    directory.mkdir(exist_ok=True)
    path = directory / f"desk_1_{dt.date.today()}.csv"
    with path.open("w") as handle:
        writer = None
        for name in SERIES[:3]:
            for record in run(name, rows[name[4:]], metadata):
                if writer is None:
                    writer = csv.DictWriter(handle, fieldnames=list(record))
                    writer.writeheader()
                    print(*list(record)[:19])
                writer.writerow(record)
                handle.flush()
                print(*list(record.values())[:19], flush=True)


if __name__ == "__main__":
    main()
