from PIL import Image
from card import make_card, W, H
from qr_make import read_qr


def test_card_qr_still_reads(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    link = make_card("R1", "Test", "card.png")
    assert read_qr("card.png") == link

def test_card_is_the_right_size(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    make_card("P5", "Test", "card.png")
    assert Image.open("card.png").size == (W,H)