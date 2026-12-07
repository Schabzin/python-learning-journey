import os
from datetime import datetime, timedelta
from clips import list_clips

def test_offset_is_an_input(tmp_path):
    clip = tmp_path / "VID00001.AVI"
    clip.write_bytes(b"x" * 10)
    when = datetime(2026, 12, 6, 6, 30, 0).timestamp()
    os.utime(clip, (when, when))
    no_fix = list_clips(tmp_path, timedelta(0))
    old_fix = list_clips(tmp_path)
    assert no_fix[0]["real"] == datetime(2026, 12, 6, 6, 30, 0)
    assert old_fix[0]["real"] == datetime(2026, 12, 6, 6, 30, 0) + timedelta(days=311, hours=20, minutes=7, seconds=6)