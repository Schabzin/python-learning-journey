from golinks import app, clean


def client():
    app.config["TESTING"] = True
    return app.test_client()

def test_clean_tidies_codes():
    assert clean(" fb1 ") == "FB1"
    assert clean("") is None
    assert clean(None) is None

def test_known_code_redirects():
    r = client().get("/go/FB1")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("utm_source=facebook&utm_campaign=december")

def test_lowercase_code_still_works():
    r = client().get("/go/tt1")
    assert r.status_code == 302
    assert "utm_source=tiktok" in r.headers["Location"]

def test_unknown_code_is_refused():
    r = client().get("/go/XX9")
    assert r.status_code == 404
    assert "Location" not in r.headers
    