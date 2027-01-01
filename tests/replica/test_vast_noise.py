import numpy as np

from cit_replica.vast_noise import windows


def test_windows_reports_exact_copy_as_no_miss() -> None:
    moves = np.sin(np.arange(60.0)) / 100
    rows = windows(moves, moves, 30)
    assert rows.shape == (31, 3)
    assert np.allclose(rows[:, 0], 1.0) and np.allclose(rows[:, 2], 0.0)
