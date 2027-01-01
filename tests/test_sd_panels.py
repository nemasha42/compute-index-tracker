"""Box reading, month axis and bar labels for the Silicon Data chart datasets."""

from pathlib import Path

import numpy as np
import pytest

from cit_replica.sd_panels import (
    Panel,
    month_axis,
    printed_last,
    read_box,
    residual_bars,
)
from cit_replica.sd_trace import Image, Text


def test_read_box_returns_the_five_levels() -> None:
    mask = np.zeros((100, 40), dtype=bool)
    mask[10:12, 10:30] = True  # upper whisker cap
    mask[12:30, 19:21] = True
    mask[30:32, :] = True  # P75
    mask[32:70, 0:2] = True
    mask[32:70, 38:40] = True
    mask[50:52, :] = True  # median
    mask[70:72, :] = True  # P25
    mask[72:90, 19:21] = True
    mask[90:92, 10:30] = True  # lower whisker cap
    assert read_box(mask, 100) == pytest.approx((110.5, 130.5, 150.5, 170.5, 190.5))


def test_read_box_rejects_an_empty_mask() -> None:
    with pytest.raises(ValueError):
        read_box(np.zeros((20, 20), dtype=bool), 0)


def test_month_axis_handles_years_and_unreadable_labels() -> None:
    items = [
        Text(name, x - 20, 1390, 40, 20)
        for name, x in [("Apr 2025", 300), ("Jun", 500), ("AUS", 700), ("Oct", 900), ("2026", 1200)]
    ]
    january, pitch = month_axis(items)
    assert pitch == pytest.approx(100)
    assert january == pytest.approx(0)


def test_printed_last_assigns_channels_by_position() -> None:
    items = [Text("$8.05 0.0%", 124, 480, 200, 40), Text("$8.70", 500, 480, 100, 40)]
    assert printed_last(items) == {"hyperscaler": 8.05, "neocloud": 8.70}


def test_residual_bars_maps_labels_to_months_by_position() -> None:
    axis = [
        Text(name, 260 + 250 * n - 30, 1375, 60, 20)
        for n, name in enumerate(["Apr 2025", "Jun", "Aug", "Oct", "Dec", "Feb"])
    ]
    values = [Text("$19,432", 260 - 50, 900, 100, 30), Text("$18,761", 510 - 50, 900, 100, 30)]
    repeat = [Text("$18,761", 510 - 50, 900, 100, 30)]
    assert residual_bars(axis + values + repeat) == {"2025-04": 19432, "2025-06": 18761}


def test_crop_doubles_pixels_and_saves_a_readable_png(tmp_path: Path) -> None:
    source = Panel.__new__(Panel)
    source.rgb = np.zeros((4, 4, 3), dtype=np.int16)
    source.rgb[1, 2] = (10, 20, 30)
    source.height, source.width = 4, 4
    part = Panel.crop(source, 1, 1, 2, 2)
    part.save(tmp_path / "part.png")
    again = Image(tmp_path / "part.png")
    assert (again.width, again.height) == (4, 4)
    assert again.rgb[0, 2].tolist() == [10, 20, 30]
    assert again.rgb[1, 3].tolist() == [10, 20, 30]
