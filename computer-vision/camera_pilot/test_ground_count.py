from datetime import datetime
from ground_count import load_events, summarise


def ev(minute, move):
    return {"when": datetime(2026, 12, 8, 6, minute, 0), "move": move, "note": ""}


def test_counts_and_peak():
    s = summarise([ev(5, "in"), ev(6, "in"), ev(20, "out")], 0)
    assert (s["in"], s["out"], s["peak"], s["left_on"]) == (2, 1, 2, 1)


def test_people_already_on_board_can_get_out_first():
    s = summarise([ev(1, "out"), ev(2, "out")], 2)
    assert s["left_on"] == 0
    assert s["problems"] == []


def test_impossible_count_is_flagged():
    s = summarise([ev(1, "out")], 0)
    assert s["problems"] == ["06:01:00 more out than in - check the count"]


def test_unknown_move_is_flagged_not_counted():
    s = summarise([ev(1, "inn")], 0)
    assert s["in"] == 0
    assert "unknown move 'inn'" in s["problems"][0]


def test_load_events_sorts_by_time(tmp_path):
    path = tmp_path / "events.csv"
    path.write_text("camera_time,move,note\n"
                    "2026-12-08 06:20:00,out,\n"
                    "2026-12-08 06:10:00, In ,child\n")
    events = load_events(path)
    assert [e["move"] for e in events] == ["in", "out"]
    assert events[0]["note"] == "child"