import numpy as np

from cit_replica.levels import steadiest


def test_steadiest_picks_the_proportional_series() -> None:
    rng = np.random.default_rng(2)
    published = np.exp(np.cumsum(rng.normal(0, 0.01, 100)))
    levels = {"noise": rng.uniform(1, 2, 100), "scaled": 1.7 * published}
    assert steadiest(levels, published, 50) == "scaled"
