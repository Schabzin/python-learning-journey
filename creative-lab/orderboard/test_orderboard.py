import pytest
from orderboard import add_order, app, mark_notified, mark_ready, open_orders, to_cents, to_whatsapp


@pytest.fixture
def client(tmp_path):
    app.config["DB"] = str(tmp_path / "test.db")
    return app.test_client()


def test_new_order_starts_as_preparing(client):
    no = add_order("Thabo", "", "2 kotas", 5000, "walk-in")
    rows = open_orders()
    assert no == 1
    assert rows[0]["status"] == "preparing"
    assert rows[0]["ready_at"] is None


def test_empty_name_is_refused_and_not_saved(client):
    page = client.post("/", data={"name": " ", "items": "1 kota", "source": "walk-in"})
    assert b"Please type the customer" in page.data
    assert len(open_orders()) == 0


def test_good_order_is_saved_then_redirected(client):
    page = client.post("/", data={"name": "Lerato", "items": "ribs","amount": "120", "source": "whatsapp"})
    assert page.status_code == 302
    assert len(open_orders()) == 1


def test_money_becomes_cents():
    assert to_cents("45") == 4500
    assert to_cents("R45.50") == 4550
    assert to_cents("45.5") is None
    assert to_cents("free") is None


def test_phone_becomes_whatsapp():
    assert to_whatsapp("073 123 4567") == "27731234567"
    assert to_whatsapp("+27 73 123 4567") == "27731234567"
    assert to_whatsapp("073 123 456") is None


def test_refused_form_keeps_what_was_typed(client):
    page = client.post("/", data={"name": "Lerato", "items": "", "source": "walk-in"})
    assert b'value="Lerato"' in page.data


def test_second_ready_tap_keeps_the_first_time(client):
    no = add_order("Thabo", "", "2 kotas", 5000, "walk-in")
    mark_ready(no)
    first = open_orders()[0]["ready_at"]
    mark_ready(no)
    assert open_orders()[0]["status"] == "ready"
    assert open_orders()[0]["ready_at"] == first


def test_board_shows_numbers_but_never_names(client):
    add_order("Thabo", "", "2 kotas", 5000, "walk-in")
    page = client.get("/board")
    assert b">1</p>" in page.data
    assert b"Thabo" not in page.data


def test_tell_only_after_ready_and_saves_the_time(client):
    no = add_order("Lerato", "073 123 4567", "ribs", 12000, "whatsapp")
    client.post(f"/tell/{no}")
    assert open_orders()[0]["notified_at"] is None
    mark_ready(no)
    page = client.post(f"/tell/{no}")
    assert page.headers["Location"].startswith("https://wa.me/27731234567?text=Hello%20Lerato")
    assert open_orders()[0]["notified_at"] is not None