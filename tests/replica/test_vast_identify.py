import numpy as np

from cit_replica.vast_identify import equivalent


def test_equivalent_keeps_twins_and_drops_a_clearly_worse_setting() -> None:
    noise = np.random.default_rng(1).normal(size=200) ** 2
    squared = np.array([noise, noise, noise + 5.0])
    assert equivalent(squared).tolist() == [True, True, False]
