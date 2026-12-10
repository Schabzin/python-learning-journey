import numpy as np
import cv2
from qr_make import make_qr, read_qr

def test_qr_reads_back_its_own_link(tmp_path):
    f = str(tmp_path / "qr.png")
    link = make_qr("R1", f)
    assert read_qr(f) == link

def test_blank_picture_reads_nothing(tmp_path):
    f = str(tmp_path / "blank.png")
    cv2.imwrite(f, np.full((200, 200, 3), 255, dtype=np.uint8))
    assert read_qr(f) == ""