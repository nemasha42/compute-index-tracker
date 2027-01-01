from datetime import date

from cit_replica.page import HEIGHT, chart, path


def test_path_breaks_at_missing_values() -> None:
    drawn = path([0.0, 1.0, 2.0, 3.0], [1.0, None, 2.0, 2.0], 0.0, 4.0)
    assert drawn.count("M") == 2 and drawn.count("L") == 1


def test_chart_has_legend_data_and_shading() -> None:
    days = [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)]
    figure = chart("T", days, {"published": [1.0, 2.0, 3.0], "replica": [1.0, None, 3.0]},
                   date(2026, 1, 2))
    assert f"0 0 900 {HEIGHT}" in figure
    assert 'class="unseen"' in figure and "2026-01-03" in figure and "replica" in figure
    assert "NaN" not in figure
