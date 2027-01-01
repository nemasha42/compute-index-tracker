import datetime as dt

import numpy as np

from cit_replica.sd_trace import (
    Edge,
    Text,
    _runs,
    anchor_printed,
    date_range,
    error_report,
    fit_polyline,
)


def test_runs_groups_neighbouring_rows() -> None:
    assert _runs([1, 2, 3, 7, 8, 12]) == [(1, 3), (7, 8), (12, 12)]


def test_error_report_on_identical_series() -> None:
    days = {dt.date(2026, 1, 1) + dt.timedelta(days=n): 2.0 + (n % 3) * 0.1 for n in range(10)}
    assert error_report(days, days) == (
        "days=10 rmse=0.000% worst=0.000% to_the_cent=100% daily_change_corr=1.000"
    )


def test_date_range_allows_missing_space() -> None:
    items = [Text("Apr1, 2025 – Dec 30, 2026 • Daily", 0, 0, 0, 0)]
    assert date_range(items) == (dt.date(2025, 4, 1), dt.date(2026, 12, 30))


def test_fit_polyline_recovers_vertices_from_stroke_edges() -> None:
    truth = np.array([50.0, 40.0, 60.0, 55.0, 70.0, 45.0])
    vertex_x = 100 + 20.0 * np.arange(len(truth))
    radius = 3.0
    edges = []
    for column in np.arange(100.5, 200.0):
        u = column + np.linspace(-radius, radius, 601)
        inside = (u >= 100) & (u <= 200)
        centre = np.interp(u[inside], vertex_x, truth)
        lift = np.sqrt(np.maximum(radius**2 - (u[inside] - column) ** 2, 0))
        edges.append(Edge(float(column), float((centre - lift).min()), True))
        edges.append(Edge(float(column), float((centre + lift).max()), False))
    rows, shift, misfit = fit_polyline(edges, 100.0, 200.0, len(truth) - 1, None)
    assert shift == 0.0
    assert misfit < 0.3
    assert np.abs(rows[1:-1] - truth[1:-1]).max() < 1.0


def test_anchor_printed_replaces_hidden_low_only() -> None:
    items = [
        Text("Low", 1000, 405, 60, 28),
        Text("$0.84", 1000, 440, 150, 60),
        Text("Mar 11", 1000, 512, 90, 30),
    ]
    values = {dt.date(2025, 3, 11): 0.88, dt.date(2026, 3, 11): 1.30, dt.date(2026, 3, 12): 1.31}
    out = anchor_printed(items, values)
    assert out[dt.date(2025, 3, 11)] == 0.84
    assert out[dt.date(2026, 3, 11)] == 1.30
