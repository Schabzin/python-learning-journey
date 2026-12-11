from golinks import app, clean, count_clicks, sales_by_code


def client(tmp_path):
    app.config["TESTING"] = True
    app.config["DB"] = str(tmp_path / "test.db")
    return app.test_client()

def test_clean_tidies_codes():
    assert clean(" fb1 ") == "FB1"
    assert clean("") is None
    assert clean(None) is None

def test_known_code_redirects(tmp_path):
    r = client(tmp_path).get("/go/FB1")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("utm_source=facebook&utm_campaign=december")

def test_lowercase_code_still_works(tmp_path):
    r = client(tmp_path).get("/go/tt1")
    assert r.status_code == 302
    assert "utm_source=tiktok" in r.headers["Location"]

def test_unknown_code_is_refused(tmp_path):
    r = client(tmp_path).get("/go/XX9")
    assert r.status_code == 404
    assert "Location" not in r.headers

def test_known_clicks_are_logged(tmp_path):
    c = client(tmp_path)
    c.get("/go/FB1")
    c.get("/go/fb1")
    c.get("/go/TT1")
    assert count_clicks("FB1") == 2
    assert count_clicks("TT1") == 1

def test_unknown_code_is_not_logged(tmp_path):
    client(tmp_path).get("/go/XX9")
    assert count_clicks("XX9") == 0

def test_till_tap_saves_one_sale(tmp_path):
    r = client(tmp_path).post("/till/P5")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/till?saved=P5")
    assert sales_by_code() == {"P5": 1}

def test_till_cannot_sell_with_get(tmp_path):
    r = client(tmp_path).get("/till/P5")
    assert r.status_code == 405
    assert sales_by_code() == {}

def test_till_refuses_unknown_code(tmp_path):
    r = client(tmp_path).post("/till/XX9")
    assert r.status_code == 404
    assert sales_by_code() == {}

def test_report_page_uses_real_clicks_and_sales(tmp_path):
    c = client(tmp_path)
    c.get("/go/P5")
    c.post("/till/P5")
    page = c.get("/report").get_data(as_text=True)
    assert "P5: 1 click, 1 booking, 100% of clicks booked" in page
    