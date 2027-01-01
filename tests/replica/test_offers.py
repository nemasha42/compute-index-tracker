import numpy as np

from cit_replica.offers import figures, select

CHEAP, DEAR = ("H100", 1, "a"), ("H100", 8, "b")


def test_availability_figure_moves_only_when_offers_come_and_go() -> None:
    out = figures([{CHEAP: 2.0, DEAR: 4.0}, {CHEAP: 3.0, DEAR: 5.0}, {DEAR: 6.0}, {}])
    assert np.allclose(out["mean"][:3], [3.0, 4.0, 6.0])
    assert np.allclose(out["availability"][:3], [3.0, 3.0, 4.0])
    assert np.allclose(out["count"][:3], [2, 2, 1])
    assert np.isnan(out["count"][3])


def test_select_takes_the_direction_from_the_first_half() -> None:
    rng = np.random.default_rng(1)
    columns = rng.normal(size=(200, 20))
    chosen, later = select(columns, -columns[:, 4] + rng.normal(0, 0.3, 200))
    assert chosen == 4
    assert later > 0.8
