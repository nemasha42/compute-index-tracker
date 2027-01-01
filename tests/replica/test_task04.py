"""Evaluation regressions on invented dates, quotes and levels."""

from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from cit_replica import desk_replica as desk
from cit_replica import ornn_run as scan
from cit_replica import sd_replica as sd
from cit_replica import sd_weekly
from cit_replica.desk_chain import Published
from cit_replica.desk_diagnostics import log_steps
from cit_replica.ornn_ocpi import daily_mean_of_hourly, formula
from cit_replica.ornn_score import FRESH, START, VIEW, changes, report

DAY = timedelta(days=1)


def test_pooled_quantiles() -> None:
    t = datetime(2024, 1, 1, tzinfo=UTC)
    venues = [[(t, 1.0, 10)], [(t, 3.0, 8), (t, 90.0, 1)]]
    assert formula(venues, [0.5, 0.5], 0.1) == pytest.approx(2.0)


def test_missing_hour() -> None:
    t = datetime(2024, 1, 1, tzinfo=UTC)
    with pytest.raises(ValueError, match="missing"):
        daily_mean_of_hourly(
            {t + timedelta(hours=i): 4.0 for i in range(1, 24)}, 0, "UTC"
        )


def test_causal_lags() -> None:
    assert min(scan.LAGS) == 0


def test_training_eligibility() -> None:
    history = {START + i * DAY: 3.0 for i in range((VIEW - START).days)}
    assert scan.eligible_inputs({"a": history, "b": {VIEW: 1.0}}) == ["a"]


def test_fresh_pooling() -> None:
    inputs = {"s/v/A/t/min": {START: 4.0}, "s/v/B/t/min": {START: 2.0}}
    assert scan.fresh_inputs(inputs, "X", "historical") == {"s/v/X/t/min": {START: 2.0}}


def test_public_extension(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for attr, source, d, value in [
        ("TARGET", "nov", FRESH - DAY, 2),
        ("PUBLIC", "public", FRESH, 3),
    ]:
        path = tmp_path / attr
        tag = "data.ornn.com" if source == "public" else "shivmuru"
        path.write_text(f"series,date,value,source_url\nORNNX,{d},{value},{tag}\n")
        monkeypatch.setattr(scan, attr, path)
    assert scan.history_for("X") == {FRESH - DAY: 2, FRESH: 3}


def test_short_registered_history(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    registry = tmp_path / "registry"
    registry.write_text("registered\n")
    days = [FRESH + i * DAY for i in range(59)]
    with pytest.raises(ValueError, match="60"):
        report(
            "fresh",
            days,
            dict.fromkeys([FRESH - DAY, *days], 2.0),
            np.ones(59),
            1.0,
            "registered",
            registry,
        )
    assert not capsys.readouterr().out


def test_desk_age_cutoff_and_collector() -> None:
    days = [str(date(2025, 1, 1) + i * DAY) for i in range(40)]
    rows = [(days[0], "v", "H100", "a", 3.0)]
    rows += [(d, "v", "H100-PCIE", "b", 5.0) for d in days[2:]]
    rows += [(days[2], "late", "H100", "a", 4.0)]
    quotes, vendors, variants = desk.panel(rows, days, days[1], 7)
    assert vendors == ["v"] and variants == []
    assert quotes.ages[7, 0] == 7 and np.isnan(quotes[8, 0, 0])
    full, vendors, variants = desk.panel(rows, days, days[-1])
    assert vendors == ["late", "v"] and variants == ["H100-PCIE"]
    assert full[2, 1, 1] == 5.0


def test_training_cutoffs_and_starts(monkeypatch: pytest.MonkeyPatch) -> None:
    days = np.array([str(date(2025, 1, 1) + i * DAY) for i in range(50)])
    rows = [(d, v, "H100", "a", 2.0) for v in "abc" for d in days]
    stops: list[str] = []
    attempts: list[int] = []
    original = desk.panel

    def record_panel(
        rows: list, dates: list[str], end: str, limit: int | None
    ) -> tuple:
        stops.append(end)
        return original(rows, dates, end, limit)

    def record_fit(
        x: np.ndarray,
        target: np.ndarray,
        seed: tuple,
        start: int,
        equal: bool,
        starts: int,
    ) -> tuple[np.ndarray, np.ndarray]:
        attempts.append(starts)
        return np.r_[np.ones(3) / 3, 1.0], np.empty(0)

    monkeypatch.setattr(desk, "panel", record_panel)
    monkeypatch.setattr(desk, "fit", record_fit)
    _, scores, _ = desk.select(rows, days, np.full(50, 2.0), (2.0, 2.0), 0)
    assert len(scores) == 4 and stops == list(days[9:49:10]) * 4
    desk.estimate(np.ones((50, 3)), np.ones(50), (2.0, 2.0), 0, False)
    assert attempts == [1] * 4 + [500] * 4 + [1] * 4 + [500] * 5


def test_desk_gap_and_log_metrics() -> None:
    monday = date(2026, 8, 31)
    dates = tuple(monday + i * DAY for i in (0, 1, 3, 4, 7, 8))
    levels = np.array([2.0, 2.2, 2.4, 2.0, 3.0, 4.0])
    steps = log_steps(Published("X", dates, levels, 0.0))
    assert np.isnan(steps[:3]).all() and np.isfinite(steps[3:]).all()


def test_desk_paired_log_returns() -> None:
    levels = np.array([2.0, 2.2, 2.4, 2.0, 3.0, 4.0])
    levels[2] = np.nan
    model = np.array([2.0, 4.0, 1.0, 5.0, 2.0, 3.0])
    real = np.column_stack((levels, levels))
    out = desk.metrics(real, np.column_stack((model, model)))
    assert out["dP"] == pytest.approx(
        np.corrcoef(
            np.diff(np.log(levels))[[0, 3, 4]], np.diff(np.log(model))[[0, 3, 4]]
        )[0, 1],
        abs=1e-6,
    )


def test_daily_log_changes() -> None:
    days = [START + i * DAY for i in (0, 1, 2, 4, 5)]
    x = np.array([2.0, 4.0, 3.0, 9.0, 2.0])
    y = np.array([2.0, 1.0, 5.0, 1.0, 3.0])
    expected = np.corrcoef(
        np.diff(np.log(x))[[0, 1, 3]], np.diff(np.log(y))[[0, 1, 3]]
    )[0, 1]
    assert sd.score(
        dict(zip(days, x)), dict(zip(days, y))
    ).change_correlation == pytest.approx(expected)
    np.testing.assert_allclose(changes(days, x), np.diff(np.log(x))[[0, 1, 3]])
    coefficient, count = sd_weekly.comovement(
        dict(zip(days, x)), dict(zip(days, y)), tuple(range(7))
    )
    assert count == 3 and coefficient == pytest.approx(expected)
