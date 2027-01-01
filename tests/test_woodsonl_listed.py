import datetime as dt
import statistics

from cit_replica.woodsonl_listed import combine, provider_prices

ROW = {"gpu_model": "H200", "rental_type": "on_demand", "provider": "a",
       "date": "2026-03-01", "price_median_usd": "2"}


def test_provider_prices_leaves_out_hyperscalers_and_spot() -> None:
    rows = [ROW, {**ROW, "price_median_usd": "4"}, {**ROW, "provider": "aws"},
            {**ROW, "rental_type": "spot"}]
    assert provider_prices(rows, "H200") == {"a": {dt.date(2026, 3, 1): 3.0}}


def test_combine_drops_a_price_older_than_the_carry_window() -> None:
    first = dt.date(2026, 3, 1)
    panel = {"a": {first: 2.0}, "b": {first: 4.0, dt.date(2026, 4, 15): 4.0}}
    out = combine(panel, statistics.mean, first, dt.date(2026, 4, 15))
    assert out[dt.date(2026, 3, 31)] == 3.0
    assert out[dt.date(2026, 4, 15)] == 4.0
