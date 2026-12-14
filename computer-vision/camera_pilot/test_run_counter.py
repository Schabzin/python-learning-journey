from datetime import datetime
from run_counter import crossing_row, measured_fps, point_for_counter


def test_frame_number_becomes_camera_time():
    start = datetime(2026, 12, 8, 6, 3, 0)
    row = crossing_row(start, 900, 30.0, "IN", 7)
    assert row == ("2026-12-08 06:03:30", "in", "id 7")


def test_out_is_lowercase_like_ground_truth():
    start = datetime(2026, 12, 8, 6, 3, 0)
    assert crossing_row(start, 0, 30.0, "OUT", 2)[1] == "out"


def test_measured_fps_uses_the_srt_seconds():
    start = datetime(2026, 12, 8, 6, 3, 24)
    end = datetime(2026, 12, 8, 6, 4, 23)
    assert round(measured_fps(1011, start, end), 2) == 16.85


def test_vertical_line_gives_the_counter_centre_x():
    assert point_for_counter(120, 400, "x") == (400, 120)


def test_horizontal_line_keeps_day108_order():
    assert point_for_counter(120, 400, "y") == (120, 400)