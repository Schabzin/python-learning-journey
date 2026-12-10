import sqlite3
from datetime import datetime, timezone
from flask import Flask, redirect, abort

app = Flask(__name__)
app.config["DB"] = "clicks.db"

LINKS = {
    "FB1": "https://schabzin.github.io/store-sample/?utm_source=facebook&utm_campaign=december",
    "TT1": "https://schabzin.github.io/store-sample/?utm_source=tiktok&utm_campaign=december",
    "WA1": "https://schabzin.github.io/store-sample/?utm_source=whatsapp&utm_campaign=december",
    "P5": "https://schabzin.github.io/store-sample/?utm_source=poster&utm_campaign=december",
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

def clicks_by_code():
    """Every codes's tap count from the tally book: {'FB1': 2, 'WA1': 1}."""
    con = db()
    rows = con.execute("SELECT code, COUNT(*) FROM clicks GROUP BY code").fetchall()
    con.close()
    return dict(rows)

def report(clicks, bookings):
    """One plain-words line per code: clicks, bookings, and what share booked."""
    lines = []
    for code in sorted(set(clicks) | set(bookings)):
        c = clicks.get(code, 0)
        b = bookings.get(code, 0)
        c_word = "click" if c == 1 else "clicks"
        b_word = "booking" if b == 1 else "bookings"
        if c == 0:
            rate = "no clicks recorded"
        elif b > c:
            rate = "more bookings than clicks - some came without the link"
        else:
            rate = f"{round(b * 100 / c)}% of clicks booked"
        lines.append(f"{code}: {c} {c_word}, {b} {b_word}, {rate}")
    return lines


@app.route("/go/<code>")
def go(code):
    code = clean(code)
    if code is None or code not in LINKS:
        abort(404)
    log_click(code)
    return redirect(LINKS[code], code=302)

