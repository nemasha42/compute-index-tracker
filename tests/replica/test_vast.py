from datetime import date, datetime, timedelta

import numpy as np

from cit_replica import vast_history, vast_ornn


def test_merge_joins_instances_and_drops_unreadable_values() -> None:
    labels = {"rented": "yes", "verified": "any"}
    out = vast_history.merge([
        {"metric": labels, "values": [[1, "2.0"], [2, "NaN"]]},
        {"metric": labels, "values": [[3, "4.0"], [4, "x"]]},
    ])
    assert out == {"rented=yes/verified=any": {1: 2.0, 3: 4.0}}


def test_window_mean_covers_the_day_before_midnight_new_york() -> None:
    day = date(2026, 3, 1)
    end = int(datetime(2026, 3, 1, tzinfo=vast_ornn.NEW_YORK).timestamp())
    points = {end - 3600 * k: 1.0 for k in range(1, 25)}
    points[end] = 100.0
    assert vast_ornn.window_mean(points, day) == 1.0
    assert np.isnan(vast_ornn.window_mean(points, day + timedelta(2)))
