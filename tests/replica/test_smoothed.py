import numpy as np

from cit_replica.smoothed import level_error, share_as_high, smoothed


def test_smoothing_is_the_thirty_seventy_step_and_restarts_after_a_gap() -> None:
    out = smoothed(np.array([1.0, 2.0, np.nan, 4.0]), 0.3)
    assert np.allclose(out[[0, 1, 3]], [1.0, 1.3, 4.0])
    assert np.isnan(out[2])


def test_level_error_uses_the_scale_of_the_earlier_days() -> None:
    published = np.ones(80)
    level = np.concatenate([np.full(40, 2.0), np.full(40, 2.02)])
    assert np.isclose(level_error(level, published, 40), 0.01)


def test_share_ignores_undefined_shifted_scores() -> None:
    assert share_as_high([0.1, 0.5, float("nan"), 0.2], 0.2) == 2 / 3
    assert np.isnan(share_as_high([0.1], float("nan")))
