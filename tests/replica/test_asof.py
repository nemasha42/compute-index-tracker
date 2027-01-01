from datetime import date

from cit_replica.asof import CUTOFFS, History


def history_with(stamps: list[int]) -> History:
    history = History.__new__(History)
    history.commits = [(stamp, f"c{i}") for i, stamp in enumerate(stamps)]
    history.stamps = stamps
    history.days = {f"c{i}": [i] for i in range(len(stamps))}
    history.parsed = {}
    return history


def test_cutoff_takes_the_last_commit_made_before_it() -> None:
    day = date(2026, 3, 2)
    noon = int(CUTOFFS["19:00 UTC"](day).timestamp()) - 7 * 3600
    history = history_with([noon, noon + 8 * 3600])  # 12:00 and 20:00 UTC
    assert history.rows(day, CUTOFFS["19:00 UTC"]) == [0]
    assert history.rows(day, CUTOFFS["end of day"]) == [1]
    assert history.rows(date(2026, 3, 4), CUTOFFS["end of day"]) == []
