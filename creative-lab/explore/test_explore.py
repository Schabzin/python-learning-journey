from markupsafe import escape
from explore import app, PLACES, wa_link, CODES, count_visits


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


def client(tmp_path):
    app.config["DB"] = str(tmp_path / "test.db")
    return app.test_client()


def test_nine_codes():
    assert len(CODES) == 9
    assert CODES["CAR-FB"] == ("carwash", "facebook")


def test_go_lands_on_the_card(tmp_path):
    r = client(tmp_path).get("/go/lng-wa")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/#lounge")
    assert count_visits("lounge") == 1


def test_unknown_code_is_not_counted(tmp_path):
    r = client(tmp_path).get("/go/XX9")
    assert r.status_code == 404
    assert count_visits("lounge") == 0