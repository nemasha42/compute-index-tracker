from datetime import UTC, date, datetime

import pytest

from cit_replica.vast_taken import taken, weighted


def test_taken_counts_only_offers_gone_by_the_next_snapshot() -> None:
    first = {("a", "1"): (2.0, 1, True), ("b", "8"): (3.0, 8, False)}
    shots = [(datetime(2026, 10, 1, 12, tzinfo=UTC), first),
             (datetime(2026, 10, 1, 20, tzinfo=UTC), {("a", "1"): (2.0, 1, True)}),
             (datetime(2026, 10, 3, 12, tzinfo=UTC), {})]
    assert dict(taken(shots, False)) == {date(2026, 10, 1): [(3.0, 8)]}
    assert dict(taken(shots, True)) == {}


def test_weighted_mean_counts_gpus() -> None:
    assert weighted([(1.0, 1), (3.0, 3)], 0.0) == pytest.approx(2.5)
