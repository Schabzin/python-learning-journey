import sqlite3
from datetime import datetime, timezone
from flask import Flask, redirect, abort

app = Flask(__name__)
app.config["DB"] = "clicks.db"

LINKS = {
    "FB1": "https://schabzin.github.io/store-sample/?utm_source=facebook&utm_campaign=december",
    "TT1": "https://schabzin.github.io/store-sample/?utm_source=tiktok&utm_campaign=december",
    "WA1": "https://schabzin.github.io/store-sample/?utm_source=whatsapp&utm_campaign=december",
}

def clean(code):
    """People type codes: ' fb1 ' -> 'FB1'. None if nothing usable."""
    code = (code or "").strip().upper()
    return code or None

def db():
    """Open the database; make the clicks table the first time."""
    con = sqlite3.connect(app.config["DB"])
    con.execute("CREATE TABLE IF NOT EXISTS clicks ("
                "id INTEGER PRIMARY KEY, "
                "code TEXT NOT NULL, "
                "at TEXT not null)")
    return con


def log_click(code):
    at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    con = db()
    with con:
        con.execute("INSERT INTO clicks (code, at) VALUES (?, ?)", (code, at))
    con.close()


def count_clicks(code):
    con = db()
    n = con.execute("SELECT COUNT(*) FROM clicks WHERE code = ?", (code,)).fetchone()[0]
    con.close()
    return n


@app.route("/go/<code>")
def go(code):
    code = clean(code)
    if code is None or code not in LINKS:
        abort(404)
    log_click(code)
    return redirect(LINKS[code], code=302)