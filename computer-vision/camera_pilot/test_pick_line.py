import cv2
import numpy as np
from pick_line import grab_frame


def make_video(path, frames=20):
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (64, 48))
    for _ in range(frames):
        out.write(np.zeros((48, 64, 3), dtype=np.uint8))
    out.release()


def test_grab_frame_returns_a_picture(tmp_path):
    path = tmp_path / "clip.AVI"
    make_video(path)
    assert grab_frame(path, 5).shape == (48, 64, 3)


def test_frame_past_the_end_gives_none(tmp_path):
    path = tmp_path / "clip.AVI"
    make_video(path)
    assert grab_frame(path, 500) is None