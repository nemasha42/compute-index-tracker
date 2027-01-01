"""Silicon Data replica, identifiability and Monday test on invented numbers."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import pytest

from cit_replica import sd_data, sd_drivers, sd_identify, sd_replica, sd_weekly

START = dt.date(2030, 1, 7)  # a Monday


def day(n: int) -> dt.date:
    return START + dt.timedelta(n)


def test_windows_do_not_overlap_and_december_is_unspent() -> None:
    assert sd_data.TRAIN[1] < sd_data.VALIDATION[0]
    assert sd_data.VALIDATION[1] < sd_data.HOLDOUT[0]
    assert sd_data.HOLDOUT[1] < sd_data.UNSPENT_FROM


def test_published_reads_only_the_window_and_rejects_conflicts(tmp_path: Path) -> None:
    head = "series,date,value,source_url,method_of_reading\n"
    (tmp_path / "literature.csv").write_text(
        "# label\n" + head + "S,2030-01-07,5.00,x/basis-risk,export\nS,2030-01-08,5.10,x/other,export\n")
    page = tmp_path / "silicondata.csv"
    page.write_text(head + "S,2030-01-07,5.00,p,headline card\nS,2030-01-09,5.20,p,headline card\n")
    assert sd_data.published("S", (day(0), day(1)), tmp_path) == {day(0): 5.0}
    page.write_text(head + "S,2030-01-07,5.01,p,headline card\n")
    with pytest.raises(ValueError, match="two different"):
        sd_data.published("S", (day(0), day(1)), tmp_path)


def test_panel_records_filters_source_term_and_bad_prices(tmp_path: Path) -> None:
    path = tmp_path / "prices.csv"
    path.write_text(
        "source,provider,gpu_model,term,observed_date,usd_per_gpu_hour\n"
        "a,p,H100 SXM,on_demand,2030-01-07,2\na,p,H100 PCIe,on_demand,2030-01-07,4\n"
        "a,p,H100 SXM,spot,2030-01-07,1\nb,p,H100 SXM,on_demand,2030-01-07,9\n"
        "a,p,H100 SXM,on_demand,2030-01-07,unknown\na,p,A100,on_demand,2030-01-07,1\n")
    records = sd_data.panel_records("H100", (day(0), day(0)), path, {"p": "a"})
    assert sd_data.provider_means(records) == {"p": {day(0): 3.0}}


def test_cap_spreads_the_excess() -> None:
    w = sd_replica.capped(np.array([0.5, 0.1, 0.1, 0.1, 0.1, 0.1]))
    assert w[0] == pytest.approx(0.2) and w.sum() == pytest.approx(1.0)
    assert w[1:] == pytest.approx([0.16] * 5)
    with pytest.raises(ValueError, match="cannot satisfy"):
        sd_replica.capped(np.ones(4))


def test_missing_provider_is_redistributed_and_five_are_required() -> None:
    prices = np.array([[1, 2, 3, 4, 5, 9.0], [1, 2, 3, 4, 5, np.nan], [1, 2, 3, 4, np.nan, np.nan]])
    panel = sd_replica.Panel([day(0), day(1), day(2)], list("abcdef"), prices)
    out = sd_replica.aggregate(panel, np.full(6, 1 / 6), constant=1.0)
    assert out[:2] == pytest.approx([5.0, 4.0]) and np.isnan(out[2])


def test_carry_limit_and_lag() -> None:
    means = {"a": {day(0): 1.0, day(2): 2.0}}
    window = (day(0), day(5))
    now = sd_replica.build_panel(means, window, carry=2).prices[:, 0]
    assert now[:5].tolist() == [1, 1, 2, 2, 2] and np.isnan(now[5])
    late = sd_replica.build_panel(means, window, carry=2, lag=1).prices[:, 0]
    assert np.isnan(late[0]) and late[1:].tolist() == [1, 1, 2, 2, 2]


def test_weights_are_recovered_when_every_provider_reprices() -> None:
    x = np.random.default_rng(1).normal(3, 0.5, (200, 6))
    truth = np.array([0.2, 0.2, 0.2, 0.15, 0.15, 0.1])
    w, c = sd_replica.fit_weights(x, x @ truth - 0.7, 0.0, 0.2)
    assert w == pytest.approx(truth, abs=1e-3) and c == pytest.approx(-0.7, abs=1e-2)
    assert w.sum() == pytest.approx(1.0, abs=1e-6)
    low, high = sd_identify.weight_range(x, x @ truth + 0.05 * np.sin(np.arange(200)), 5)
    assert low >= 0.07 and high <= 0.13


def test_weights_of_constant_prices_are_not_identified() -> None:
    x = np.full((50, 7), 2.0)
    x[25:, 0] = 3.0
    y = x[:, 0] * 0.1 + 0.01 * np.sin(np.arange(50))
    assert sd_identify.effective_rank(x) == 1
    assert sd_identify.weight_range(x, y, 3) == pytest.approx((0.0, 0.2))


def test_score_and_carry_forward() -> None:
    target = {day(i): 2.0 + 0.1 * (i % 3) for i in range(9)}
    exact = sd_replica.score({d: v * 1.02 for d, v in target.items()}, target)
    assert exact.rmse_pct == pytest.approx(2.0) and exact.change_correlation == pytest.approx(1.0)
    assert sd_replica.carry_forward(target)[day(1)] == target[day(0)]


def test_oracle_level_removes_a_level_shift() -> None:
    panel = sd_replica.Panel([day(i) for i in range(14)], list("abcde"), np.full((14, 5), 2.0))
    target = {day(i): 1.0 if i < 7 else 1.5 for i in range(14)}
    assert sd_identify.oracle_level_rmse(panel, target, 7) == pytest.approx(0.0)
    assert sd_identify.oracle_level_rmse(panel, target, 14) > 10


def test_persistence_separates_reversal_from_rounding() -> None:
    rng = np.random.default_rng(3)
    walk = np.cumsum(rng.normal(0, 0.01, 20000))
    rounded = np.round(walk, 2)
    raw, corrected = sd_weekly.persistence(np.diff(rounded)[:-1], np.diff(rounded)[1:])
    # Theory for unit-ratio rounding: -(1/12) / (1 + 2/12) = -0.071 raw, 0 corrected.
    assert raw == pytest.approx(-0.071, abs=0.02) and abs(corrected) < 0.025
    undone = sd_weekly.persistence(np.array([1.0, -1.0]), np.array([-1.0, 1.0]), noise=0.0)
    assert undone == pytest.approx((-1.0, -1.0))
    tiny = np.array([0.01, 0.0, 0.0, 0.0, 0.0])
    assert np.isnan(sd_weekly.persistence(tiny, tiny)[1])


def test_larger_mondays_are_detected() -> None:
    rng = np.random.default_rng(5)
    values, level = {}, 100.0
    for i in range(210):
        level += rng.normal(0, 3.0 if day(i).weekday() == 0 else 0.5)
        values[day(i)] = level
    assert sd_weekly.permutation_p(values, draws=500) < 0.01
    assert sd_weekly.summarise(values, (0,), 1).share_of_variance > 0.6


def test_driver_search_finds_a_planted_lag() -> None:
    rng = np.random.default_rng(9)
    price = np.cumsum(rng.normal(0, 0.02, 200))
    index = np.concatenate([np.zeros(3), price[:-3]])
    key = ("s", "p", "on_demand")
    r, found, lag = sd_drivers.largest(index, {key: price}, 1)
    assert found == key and lag == 3 and r > 0.95
    assert sd_drivers.shift_test(index, {key: price}, 1)[0] < 0.05
