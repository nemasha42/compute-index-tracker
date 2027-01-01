import numpy as np

from cit_replica.frozen import ceiling


def test_ceiling_is_reached_and_never_beaten() -> None:
    rng = np.random.default_rng(1)
    y = rng.normal(size=60)
    moving = rng.random(60) < 0.5
    bound = ceiling(y, moving)
    centred = y - y.mean()
    best = np.where(moving, centred - centred[~moving].mean(), 0.0)
    assert np.isclose(np.corrcoef(best, y)[0, 1], bound)
    for _ in range(200):
        trial = np.where(moving, rng.normal(size=60), 0.0)
        assert np.corrcoef(trial, y)[0, 1] <= bound + 1e-12
