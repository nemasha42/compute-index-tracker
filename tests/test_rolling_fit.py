from datetime import date, timedelta

import numpy as np
import pytest

from cit_replica.rolling_fit import GRID, fit, walk


def test_fit_recovers_known_weights_and_scale() -> None:
    parts = np.random.default_rng(1).uniform(1.0, 3.0, size=(3, 40))
    published = 1.1 * (np.array([0.2, 0.5, 0.3]) @ parts)
    weights, scale = fit(parts, published, GRID)
    assert weights == pytest.approx([0.2, 0.5, 0.3])
    assert scale == pytest.approx(1.1)


def test_walk_ignores_values_of_the_predicted_month() -> None:
    days = [date(2026, 1, 1) + timedelta(i) for i in range(90)]
    parts = np.random.default_rng(2).uniform(1.0, 3.0, size=(3, 90))
    published = parts.mean(axis=0)
    changed = published.copy()
    changed[[i for i, d in enumerate(days) if d.month == 3]] *= 2
    first = walk(parts, published, days, 30, GRID)
    second = walk(parts, changed, days, 30, GRID)
    assert np.array_equal(first, second, equal_nan=True)


def test_fit_without_usable_days_fails() -> None:
    with pytest.raises(ValueError):
        fit(np.full((3, 2), np.nan), np.array([1.0, 2.0]), GRID)
