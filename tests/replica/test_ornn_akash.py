from datetime import date

from cit_replica.ornn_akash import estimate


def test_estimate_uses_only_leases_opened_by_that_day() -> None:
    leases = {date(2026, 8, 2): [(2.0, 1)], date(2026, 8, 3): [(4.0, 3)]}
    model = estimate(leases, 3, "mean")
    assert date(2026, 8, 1) not in model
    assert model[date(2026, 8, 2)] == 2.0
    assert model[date(2026, 8, 3)] == 3.5
    assert estimate(leases, 3, "median")[date(2026, 8, 3)] == 4.0
