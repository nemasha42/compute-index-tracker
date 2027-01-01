from datetime import date, timedelta

import numpy as np

from cit_replica.vast_holdout import scores

VALUES = 2 + 0.1 * np.sin(np.arange(40))
PUBLISHED = {date(2026, 1, 1) + timedelta(i): float(v) for i, v in enumerate(VALUES)}


def test_scores_exact_replica_and_scaled_copy() -> None:
    error, corr, count = scores(VALUES.copy(), PUBLISHED)
    assert error == 0 and count == 40 and np.isclose(corr, 1)
    error, corr, _ = scores(VALUES * 1.05, PUBLISHED)
    assert np.isclose(error, 0.05) and np.isclose(corr, 1)


def test_scores_skip_missing_days() -> None:
    level = VALUES.copy()
    level[5] = np.nan
    error, corr, count = scores(level, PUBLISHED)
    assert error == 0 and count == 39 and np.isclose(corr, 1)
