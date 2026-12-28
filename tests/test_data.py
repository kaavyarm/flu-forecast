import json
from datetime import date
from pathlib import Path

from fetch_data import OUT, STATES, build

DATA = json.loads(Path(OUT).read_text())


def test_all_50_states_and_the_us():
    assert len(set(STATES)) == 50
    assert set(DATA["places"]) == {*STATES, "USA"}


def test_weeks_are_saturdays_with_none_skipped():
    weeks = [date.fromisoformat(w) for w in DATA["weeks"]]
    assert all(w.weekday() == 5 for w in weeks)
    assert all((b - a).days == 7 for a, b in zip(weeks, weeks[1:], strict=False))


def test_every_place_has_every_week_and_no_negative_counts():
    for values in DATA["places"].values():
        assert len(values) == len(DATA["weeks"])
        assert all(v is None or v >= 0 for v in values)


def test_missing_reports_are_not_turned_into_zero():
    rows = [
        {"week": "2026-01-03", "place": "MA", "admissions": "12.0"},
        {"week": "2026-01-10", "place": "MA", "admissions": ""},
        {"week": "2026-01-24", "place": "MA", "admissions": "0"},
    ]
    assert build(rows)["places"]["MA"] == [12, None, None, 0]
