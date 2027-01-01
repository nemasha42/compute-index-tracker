"""Cap, smoothing and their inversion, on invented numbers."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import pytest

from cit_replica.desk_chain import (
    apply_chain,
    cut_to_cents,
    invert_smoothing,
    read_values,
    weight_interval_from_cap_hit,
)


def days(count: int) -> list[dt.date]:
    return [dt.date(2020, 1, 1) + dt.timedelta(i) for i in range(count)]


def test_inversion_recovers_the_capped_blend() -> None:
    blend = np.array([10.0, 10.2, 9.9, 10.1, 10.1])
    published, capped = apply_chain(blend, 10.0, 10.0)
    assert np.allclose(capped, blend)
    assert np.allclose(invert_smoothing(published), blend[1:])


def test_cap_limits_against_previous_blend() -> None:
    published, capped = apply_chain(np.array([20.0, 20.0]), 10.0, 10.0)
    assert np.allclose(capped, [11.0, 12.1])
    assert np.allclose(published, [10.3, 0.3 * 12.1 + 0.7 * 10.3])


def test_cap_against_published_gives_a_different_path() -> None:
    _, capped = apply_chain(np.array([20.0, 20.0]), 10.0, 10.0, reference="published")
    assert np.allclose(capped, [11.0, 1.1 * 10.3])


def test_downward_cap() -> None:
    _, capped = apply_chain(np.array([5.0]), 10.0, 10.0)
    assert np.allclose(capped, [9.0])


def test_cap_hit_identifies_the_weight() -> None:
    published, _ = apply_chain(np.array([10.0, 10.5, 15.0]), 10.0, 10.0)
    low, high = weight_interval_from_cap_hit(np.round(published, 4), 1, 0.00005)
    assert low <= 0.3 <= high
    assert high - low < 0.005


def test_no_weight_fits_an_impossible_step() -> None:
    low, high = weight_interval_from_cap_hit(np.array([10.0, 10.0, 10.0]), 1, 0.00005)
    assert np.isnan(low) and np.isnan(high)


def test_weight_must_be_positive() -> None:
    with pytest.raises(ValueError, match="weight"):
        invert_smoothing(np.array([1.0, 2.0]), 0.0)


def test_cents_use_the_middle_of_the_range() -> None:
    series = cut_to_cents(dict(zip(days(2), [1.23, 1.24])), "X")
    assert np.allclose(series.values, [1.235, 1.245])


def test_reader_skips_other_series_and_rejects_bad_numbers(tmp_path: Path) -> None:
    path = tmp_path / "values.csv"
    path.write_text("series,date,value\nDESKH100,2020-01-01,1.5\nDESKH100(quoted),2020-01-01,9\n")
    assert read_values(path) == {"DESKH100": {dt.date(2020, 1, 1): 1.5}}
    path.write_text("series,date,value\nDESKH100,2020-01-01,n/a\n")
    with pytest.raises(ValueError, match="bad value"):
        read_values(path)
