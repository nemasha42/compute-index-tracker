from datetime import date, timedelta

from cit_replica.sd_records import Record, daily


def test_stock_and_expiry() -> None:
    start = date(2026, 1, 1)
    rows: list[Record] = [
        (start, str(i), "H100", "1", 2.0, True, "invented") for i in range(1, 5)
    ]
    for offset in (0, 1, 31):
        day = start + timedelta(days=offset)
        rows.append((day, "0", "H100", "1", 2.0, True, "invented"))
        rows.append((day, "0", "H100", "1", 4.0, offset == 0, "invented"))
    series = daily(rows, True)
    assert series[start] == 2.2
    assert series[start + timedelta(days=1)] == 2.0
    assert series[start + timedelta(days=30)] == 2.0
    assert start + timedelta(days=31) not in series
    assert daily(rows, False)[start + timedelta(days=1)] == 2.2
