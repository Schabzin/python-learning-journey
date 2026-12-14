from datetime import datetime
from score import match_events, in_window, report


def ev(second, move):
    return {"when": datetime(2026, 12, 8, 6, 3, second), "move": move, "note": ""}


def test_close_events_same_move_are_caught():
    caught, missed, extra = match_events([ev(24, "out")], [ev(27, "out")])
    assert (len(caught), missed, extra) == (1, [], [])


def test_wrong_direction_is_a_miss_and_an_extra():
    caught, missed, extra = match_events([ev(54, "in")], [ev(54, "out")])
    assert (caught, len(missed), len(extra)) == ([], 1, 1)


def test_too_far_apart_is_not_a_match():
    caught, missed, extra = match_events([ev(54, "in")], [ev(37, "in")])
    assert (caught, len(missed), len(extra)) == ([], 1, 1)


def test_one_count_cannot_cover_two_people():
    caught, missed, extra = match_events([ev(24, "out"), ev(25, "out")], [ev(26, "out")])
    assert (len(caught), len(missed), extra) == (1, 1, [])


def test_in_window_keeps_only_this_clip():
    events = [ev(10, "in"), ev(30, "in"), ev(59, "out")]
    kept = in_window(events, ev(24, "")["when"], ev(50, "")["when"])
    assert [e["when"].second for e in kept] == [30]


def test_report_words_and_zero_guard():
    assert report([], [], []) == ["No real door moves in this clip."]
    lines = report([(ev(24, "out"), ev(27, "out"))], [ev(54, "in")], [ev(37, "in")])
    assert lines == ["Caught 1 of 2 door moves (50%).",
                     "Missed: in at 06:03:54",
                     "Extra: in at 06:03:37 (counted, but nobody did that)"]