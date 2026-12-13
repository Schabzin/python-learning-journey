import os
from datetime import datetime
import cv2
import numpy as np
from lens_a import clip_seconds, build_index_a


def make_video(path, seconds, fps=10):
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (64, 48))
    for _ in range(seconds * fps):
        out.write(np.zeros((48, 64, 3), dtype=np.uint8))
    out.release()


def test_clip_seconds_reads_a_real_tiny_video(tmp_path):
    path = tmp_path / "VID00001.AVI"
    make_video(path, 3)
    assert round(clip_seconds(path)) == 3


def test_broken_file_is_skipped(tmp_path):
    lens = tmp_path / "DCIMA"
    lens.mkdir()
    (lens / "VID00009.AVI").write_bytes(b"not a video")
    assert build_index_a(tmp_path) == []


def test_start_is_end_minus_length(tmp_path):
    lens = tmp_path / "DCIMA"
    lens.mkdir()
    path = lens / "VID00001.AVI"
    make_video(path, 3)
    end = datetime(2026, 12, 10, 7, 42, 0)
    os.utime(path, (end.timestamp(), end.timestamp()))
    rows = build_index_a(tmp_path)
    assert rows[0]["end"] == end
    assert rows[0]["start"] == datetime(2026, 12, 10, 7, 41, 57)