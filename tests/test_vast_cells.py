import numpy as np

from cit_replica.vast_cells import MIXES, weighted


def test_weighted_ignores_a_cell_without_a_price() -> None:
    levels = np.array([[1.0, 2.0], [3.0, np.nan]])
    counts = np.array([[1.0, 5.0], [3.0, 7.0]])
    assert weighted(levels, counts).tolist() == [2.5, 2.0]


def test_mixes_agree_when_the_three_levels_are_equal() -> None:
    same = [np.array([2.0])] * 3
    for mix in MIXES.values():
        assert np.isclose(mix(same)[0], 2.0)
