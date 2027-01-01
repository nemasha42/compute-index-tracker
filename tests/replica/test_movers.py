import numpy as np

from cit_replica.movers import correlations, search


def test_search_finds_the_driving_series_and_not_in_noise() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=(200, 50))
    y = x[:, 7] + rng.normal(0, 0.5, 200)
    best, value, placebo, later, share = search(x, y, rng)
    assert best == 7
    assert value > 0.8 > placebo
    assert later > 0.8
    assert share < 0.05
    _, noise, noise_placebo, _, _ = search(x, rng.normal(size=200), rng)
    assert noise < noise_placebo + 0.1


def test_unpriced_steps_are_left_out_not_counted_as_unchanged() -> None:
    y = np.array([1.0, -2.0, 3.0, 0.5, -1.0, 2.0])
    x = np.where(np.arange(6) < 3, y, np.nan)[:, None]
    assert correlations(x, y)[0] > 0.999
