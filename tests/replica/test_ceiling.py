import numpy as np

from cit_replica.ceiling import best_correlation, smoothers


def test_search_finds_a_planted_signal_and_not_noise() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(size=(200, 20))
    models = smoothers(x)
    assert best_correlation(models, x[:, 0] + 0.5 * rng.normal(size=200)) > 0.7
    assert best_correlation(models, rng.normal(size=200)) < 0.3
