from pathlib import Path

from cit_replica.sd_offers import DAY, DEV, START, Offer, adjustments, panel, sd_data


def sample() -> list[Offer]:
    return [Offer(START, str(i), "a", "gpu", 1, 2.0, 2.0, 0.25) for i in range(5)]


def test_stock() -> None:
    rows = sample() + [Offer(START, "0", "b", "gpu", 2, 6.0, 6.0, 0.75)]
    assert panel(rows, "V3", DEV, {})[START] == 2.6
    assert panel(rows, "V2", DEV, {})[START] == 2.4


def test_forward() -> None:
    rows = sample()
    rows[-1] = rows[-1]._replace(day=START + DAY)
    assert set(panel(rows, "V1", (START, START + 32 * DAY), {})) == {
        START + i * DAY for i in range(1, 31)
    }


def test_fixed() -> None:
    rows = sample()
    both = (
        rows
        + [r._replace(day=START + DAY) for r in rows]
        + [Offer(START, "0", "b", "gpu", 2, 6.0, 6.0, 0.75)]
    )
    assert panel(both, "V4", (START, START + DAY), {}) == {START: 2.0, START + DAY: 2.0}


def test_past() -> None:
    first = sample()[0]
    second = first._replace(count=2, listed=4.0)
    monday = second._replace(day=START + 4 * DAY, listed=90.0)
    assert adjustments([first, second, monday]) == {
        first: 0.0,
        second: 0.0,
        monday: -2.0,
    }


def test_holdout(tmp_path: Path) -> None:
    header = "series,date,value,method_of_reading,source_url\n"
    (tmp_path / "literature.csv").write_text(header)
    for value in (12, 99):
        (tmp_path / "silicondata.csv").write_text(
            header
            + f"T,2026-11-19,3,headline card,x\nT,2026-12-01,{value},headline card,x\n"
        )
        assert sd_data.published("T", DEV, tmp_path) == {START: 3.0}
