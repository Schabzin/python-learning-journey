from markupsafe import escape
from explore import app, PLACES, wa_link


def test_page_lists_every_place():
    page = app.test_client().get("/").get_data(as_text=True)
    for p in PLACES.values():
        assert str(escape(p["name"])) in page

def test_page_says_sample():
    page = app.test_client().get("/").get_data(as_text=True)
    assert "all places are fictional" in page

def test_wa_link_has_no_spaces():
    link = wa_link(PLACES["lounge"])
    assert link.startswith("https://wa.me/27732239762?text=Hi%2C")
    assert " " not in link