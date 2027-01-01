"""The diagnostics find effects planted in invented series, and not where none exist."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np

from cit_replica.desk_chain import Published, apply_chain
from cit_replica.desk_diagnostics import (
    autocorrelation,
    cap_profile,
    common_days,
    cross_correlation,
    list_event_response,
    naive_errors,
    neocloud_list_steps,
    repeats,
    sign_flip_p,
)

START = dt.date(2020, 1, 1)


def series(values: np.ndarray, half_width: float = 0.00005) -> Published:
    dates = tuple(START + dt.timedelta(i) for i in range(len(values)))
    return Published("X", dates, values, half_width)


def simulated(count: int, seed: int) -> Published:
    rng = np.random.default_rng(seed)
    blend = 5 * np.exp(np.cumsum(rng.normal(0, 0.03, count)))
    published, _ = apply_chain(blend, 5.0, 5.0)
    return series(np.round(published, 4))


def test_cap_profile_sees_the_cap_only_at_the_true_weight() -> None:
    blend = np.array([5.0, 5.1, 7.0, 5.6, 5.5, 5.5])
    published, _ = apply_chain(blend, 5.0, 5.0)
    sample = series(np.round(published, 4))
    assert cap_profile(sample, 0.3)[1:] == (1, 0)
    assert cap_profile(sample, 0.7)[1] == 0


def test_repeats_counts_unchanged_blend() -> None:
    published, _ = apply_chain(np.array([5.0, 5.4, 5.4, 5.4, 5.8]), 5.0, 5.0)
    assert repeats(series(np.round(published, 4)), 0.3)[0] == 2


def test_rolling_window_leaves_a_negative_echo() -> None:
    rng = np.random.default_rng(1)
    trades = rng.normal(0, 1, 2000)
    window = np.convolve(trades, np.ones(10) / 10, mode="valid")
    observed, p = sign_flip_p([np.diff(window)], 10, rng)
    assert observed < -0.35
    assert p < 0.01


def test_no_echo_without_a_window() -> None:
    rng = np.random.default_rng(2)
    _, p = sign_flip_p([rng.normal(0, 1, 800)], 10, rng)
    assert p > 0.05


def test_cross_correlation_sign_of_lag() -> None:
    rng = np.random.default_rng(3)
    leader = rng.normal(0, 1, 500)
    follower = np.roll(leader, 2)
    assert cross_correlation(follower, leader, 2) > 0.95
    assert abs(cross_correlation(follower, leader, -2)) < 0.2


def test_autocorrelation_of_alternating_values() -> None:
    assert autocorrelation(np.array([1.0, -1.0] * 50), 1) < -0.95


def test_naive_errors() -> None:
    one, flat = naive_errors(series(np.array([1.0, 1.0, 2.0, 2.0])), START + dt.timedelta(2))
    assert np.isclose(one, np.sqrt(0.125))
    assert np.isclose(flat, 0.5)


def test_common_days() -> None:
    first = series(np.array([1.0, 2.0, 3.0]))
    second = Published("Y", first.dates[1:], np.array([5.0, 6.0]), 0.005)
    a, b = common_days(first, second)
    assert a.dates == b.dates == first.dates[1:]
    assert list(a.values) == [2.0, 3.0]


def test_list_steps_ignore_hyperscalers_and_new_providers(tmp_path: Path) -> None:
    path = tmp_path / "prices.csv"
    rows = ["observed_date,provider,gpu_model,term,usd_per_gpu_hour,source"]
    for day, small, large in (("2020-01-01", 2.0, 5.0), ("2020-01-02", 1.0, 9.0)):
        rows.append(f"{day},smallcloud,H100,on_demand,{small},skypilot")
        rows.append(f"{day},aws,H100,on_demand,{large},skypilot")
    rows.append("2020-01-02,newcloud,H100,on_demand,3.0,skypilot")
    path.write_text("\n".join(rows) + "\n")
    steps = neocloud_list_steps("H100", path)
    assert list(steps) == [dt.date(2020, 1, 2)]
    assert np.isclose(steps[dt.date(2020, 1, 2)], np.log(0.5))


def test_list_event_response_direction() -> None:
    sample = simulated(60, 4)
    steps = np.diff(np.log((sample.values[1:] - 0.7 * sample.values[:-1]) / 0.3))
    events = {sample.dates[i + 2]: float(np.sign(steps[i])) for i in range(5, 40)}
    assert list_event_response(sample, events, 0) == (35, 1.0)
