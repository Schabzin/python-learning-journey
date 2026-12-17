import pytest
from orderboard import add_order, app, open_orders


@pytest.fixture
def client(tmp_path):
    app.config["DB"] = str(tmp_path / "test.db")
    return app.test_client()


def test_new_order_starts_as_preparing(client):
    no = add_order("Thabo", "", "2 kotas", "walk-in")
    rows = open_orders()
    assert no == 1
    assert rows[0]["status"] == "preparing"
    assert rows[0]["ready_at"] is None


def test_empty_name_is_refused_and_not_saved(client):
    page = client.post("/", data={"name": " ", "items": "1 kota", "source": "walk-in"})
    assert b"Please type the customer" in page.data
    assert len(open_orders()) == 0


def test_good_order_is_saved_then_redirected(client):
    page = client.post("/", data={"name": "Lerato", "items": "ribs", "source": "whatsapp"})
    assert page.status_code == 302
    assert len(open_orders()) == 1