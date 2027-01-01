"""Invented trades and scoring histories."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from cit_replica.ornn_data import Published, load_target
from cit_replica.ornn_models import fit, independent
from cit_replica.ornn_ocpi import (
    daily_mean_of_hourly,
    daily_pooled,
    hourly_index,
    winsorised_mean,
)
from cit_replica.ornn_score import START, calendar, changes, error, identify, report
from cit_replica.ornn_vintage import DAY, estimate, windows


def test_bounds() -> None:
    assert winsorised_mean([1, 3], [2, 2], 0) == 2
    assert winsorised_mean([1, 3], [1, 3], 0.25) == 2.5
    assert winsorised_mean([1, 90], [9, 1], 0.1) == 1
    assert winsorised_mean([4], [2], 0.2) == 4
    assert winsorised_mean([1, 2], [2, 1], 0) == winsorised_mean([1, 1, 2], [1] * 3, 0)
    for p, w, a in [([1], [0], 0.0), ([1], [1], 0.5), ([1], [1, 2], 0.0)]:
        with pytest.raises(ValueError):
            winsorised_mean(p, w, a)


@pytest.mark.parametrize("month,day,length", [(3, 8, 23), (11, 1, 25)])
@pytest.mark.parametrize("cut", [0, 16])
def test_clock(month: int, day: int, length: int, cut: int) -> None:
    start = datetime(2026, month, day, 5 if month == 3 else 4, tzinfo=UTC)
    if cut:
        start -= timedelta(hours=8)
    rows = [(start + timedelta(hours=i), float(i + 1), 1) for i in range(length)]
    hourly = hourly_index(rows, 0)
    assert len(hourly) == length
    pooled = daily_pooled(rows, 0, cut)
    assert len(pooled) == 1 and pooled == daily_mean_of_hourly(hourly, cut)
    rows.append(rows[0])
    assert daily_pooled(rows, 0, cut) != daily_mean_of_hourly(
        hourly_index(rows, 0), cut
    )


def test_recovery() -> None:
    rng = np.random.default_rng(6)
    x = rng.uniform(1, 4, (300, 5))
    w = np.arange(1, 6) / 15
    y = x @ w
    frozen = fit(x[:200], y[:200], "nnls")
    assert max(abs(frozen - w)) < 0.02 and error(x[200:] @ frozen, y[200:]) < 0.001
    before = x[200:] @ frozen
    y[200:] *= 3
    np.testing.assert_array_equal(before, x[200:] @ fit(x[:200], y[:200], "nnls"))
    with pytest.raises(ValueError):
        independent({"venue": Published()})


def test_persistence(capsys: pytest.CaptureFixture[str]) -> None:
    rng = np.random.default_rng(18)
    days = calendar(START, START + 201 * DAY)
    y = np.exp(rng.normal(0, 0.01, len(days)).cumsum())
    x = rng.uniform(0.7, 1.3, (201, 1))
    report(
        "viewed",
        days[101:],
        dict(zip(days, y)),
        x[101:] @ fit(x[:101], y[:101], "single 0"),
        float(y[:101].mean()),
    )
    assert "skill -" in capsys.readouterr().out
    z = np.repeat(x, 2, axis=1)
    identify(
        np.zeros(2), np.array([[0, *fit(z, x[:, 0], f"single {i}")] for i in range(2)])
    )
    assert "not identified" in capsys.readouterr().out


def test_gaps(tmp_path: Path) -> None:
    assert changes([START, START + 2 * DAY], np.ones(2)).size == 0
    path = tmp_path / "invented.csv"
    path.write_text(
        "series,date,value,source_url\n"
        + "".join(f"X,2026-02-04,{v},shivmuru\n" for v in (2, 3))
    )
    with pytest.raises(ValueError):
        load_target(path, "X", "nov")


def test_shift() -> None:
    walk = np.random.default_rng(8).normal(size=48024).cumsum()
    assert abs(estimate(windows(walk, 0), windows(walk, 8)) - 8) <= 2
