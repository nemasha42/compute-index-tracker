import datetime as dt

import numpy as np

from cit_replica.desk_chain import invert_smoothing
from cit_replica.desk_legs import list_leg, trade_leg, trade_weight
from cit_replica.desk_replica import fit, predict


def test_inputs() -> None:
    days = [dt.date(2024, 1, 1) + dt.timedelta(days=i) for i in range(75)]
    rows = [
        {
            "provider": v,
            "region": "US",
            "gpu_model": "H100",
            "source": "direct",
            "term": "on_demand",
            "observed_date": str(days[0]),
            "usd_per_gpu_hour": str(p),
        }
        for v, p in zip("abc", [10, 5, 5])
    ]
    legs = list_leg(days, rows, "H100", {"a": 0.9, "b": 0.05, "c": 0.05}, {"H100": 1})
    assert legs[7].carried and legs[7].value == 7 and np.isnan(legs[8].value)
    trades = trade_leg(days, [(days[0], 1, 1), (days[13], 3, 3)])
    assert trades[12].trades == 1 and np.isnan(trades[12].value)
    assert trades[13].value == 2.5 and trades[14].trades == 1
    assert trades[73].carried and np.isnan(trades[74].value)
    assert np.isnan(trade_leg(days, [])[0].value)
    for form in ("U9a", "U9b", "U9c"):
        assert trade_weight(100, "B300", form) == 0.25


def test_recovery() -> None:
    rng = np.random.default_rng(12)
    x = rng.uniform(2, 4, 10) * np.exp(
        np.cumsum(rng.normal(0, 0.06, (250, 10)) * (rng.random((250, 10)) < 0.08), 0)
    )
    truth = np.r_[np.arange(1, 11) / 55, 0.86]
    history = np.array([3.0, 3.0, *predict(x, truth, (3.0, 3.0))[0]])
    seed = (history[1], invert_smoothing(history[:2])[0])
    fitted, _ = fit(x, invert_smoothing(history)[1:], seed, 18)
    error = abs(fitted[:10] - truth[:10])
    print("weight errors", error, "maximum", error.max())
    assert error.max() < 0.001
    before = predict(x, fitted, seed)
    history[2:] = -999
    after = predict(x, fitted, (history[1], invert_smoothing(history[:2])[0]))
    np.testing.assert_array_equal(before, after)
    p, c = predict(np.full((1, 3), 10.0), np.r_[np.ones(3) / 3, 1], (1.0, 2.0))
    assert np.isclose(c[0], 2.2) and np.isclose(p[0], 1.36)
