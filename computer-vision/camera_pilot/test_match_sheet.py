from datetime import datetime
from match_sheet import parse_trip, clips_overlapping, match


def clip(name, start, end):
    day = "2026-12-08"
    return {"lens": "DCIMB", "clip": name,
            "start": parse_trip(day, start), "end": parse_trip(day, end)}


ROWS = [clip("VID1", "05:25", "05:26"), clip("VID2", "05:40", "05:41"),
        clip("VID3", "06:30", "06:31")]


def test_parse_trip():
    assert parse_trip("2026-12-08", "05:32") == datetime(2026, 12, 8, 5, 32)


def test_trip_includes_loading_before_it_left():
    results = match(ROWS, [("2026-12-08", "05:32", "06:02", 14)])
    assert [h["clip"] for h in results[0][3]] == ["VID1", "VID2"]


def test_trip_with_no_footage():
    results = match(ROWS, [("2026-12-08", "08:10", "09:00", 14)])


def test_no_arrival_time_uses_five_minutes_after():
    results = match(ROWS, [("2026-12-08", "05:37", None, 10)])
    start, end = results[0][0], results[0][1]
    assert start == parse_trip("2026-12-08", "05:27")
    assert end == parse_trip("2026-12-08", "05:42")
    assert [h["clip"] for h in results[0][3]] == ["VID2"]