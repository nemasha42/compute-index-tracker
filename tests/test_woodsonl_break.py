import datetime as dt

from cit_replica.woodsonl_break import asking

ROW = {"provider": "vast.ai", "gpu_model": "B200", "rental_type": "on_demand",
       "date": "2026-07-01", "price_median_usd": "2", "n_offers": "1"}


def test_asking_weights_regions_by_offer_count() -> None:
    rows = [ROW, {**ROW, "price_median_usd": "5", "n_offers": "2"}, {**ROW, "provider": "lambda"}]
    assert asking(rows, "B200") == {dt.date(2026, 7, 1): 4.0}
