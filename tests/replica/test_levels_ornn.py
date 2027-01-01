from datetime import timedelta

from cit_replica import levels_ornn
from cit_replica.ceiling import FIRST, ORNN_LAST


def test_target_merges_copies_inside_the_development_window(monkeypatch) -> None:
    def fake(path, name, copy, end):
        assert end == ORNN_LAST
        old = FIRST - timedelta(1)
        return {"public": {end: 2.0}, "nov": {old: 1.0, FIRST: 1.5}}[copy]

    monkeypatch.setattr(levels_ornn, "load_target", fake)
    assert levels_ornn.target("ORNNH100") == {FIRST: 1.5, ORNN_LAST: 2.0}
