import sqlite3
from datetime import datetime, timezone
from flask import Flask, redirect, abort, request, render_template_string, url_for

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
    con.execute("CREATE TABLE IF NOT EXISTS sales ("
                "id INTEGER PRIMARY KEY, code TEXT NOT NULL, at TEXT NOT NULL)")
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
    """One plain-words line per code: buyers at the till, and clicks if the code was a link."""
    lines = []
    for code in sorted(set(clicks) | set(bookings)):
        c = clicks.get(code, 0)
        b = bookings.get(code, 0)
        c_word = "click" if c == 1 else "clicks"
        b_word = "buyer" if b == 1 else "buyers"             
        if c == 0:                                           
            lines.append(f"{code}: {b} {b_word} at the till")
            continue                                         
        if b > c:
            rate = "more buyers than clicks - some came without the link"
        else:
            rate = f"{round(b * 100 / c)}% of clicks bought"
        lines.append(f"{code}: {c} {c_word}, {b} {b_word}, {rate}")
    return lines



def log_sale(code):
    at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    con = db()
    with con:
        con.execute("INSERT INTO sales (code, at) VALUES (?, ?)", (code, at))
    con.close()

def sales_by_code():
    con = db()
    rows = con.execute("SELECT code, COUNT(*) FROM sales GROUP BY code").fetchall()
    con.close()
    return dict(rows)

TILL_PAGE = """<!doctype html>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Till tally</title>
<style>
  body { font-family: sans-serif; margin: 16px; }
  button { width: 100%; font-size: 2rem; padding: 18px; margin: 8px 0; }
</style>
<h1>Which code did the customer say?</h1>
{% if saved %}<p>Saved: {{ saved }}</p>{% endif %}
{% for code in codes %}
<form method="post" action="/till/{{ code }}">
   <button>{{ code }}</button>
</form>
{% endfor %}
"""

REPORT_PAGE = """<!doctype html>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Which advert works</title>
<h1>Which advert brought people</h1>
<ul>
{% for line in lines %}<li>{{ line }}</li>{% endfor %}
</ul>
"""


@app.route("/go/<code>")
def go(code):
    code = clean(code)
    if code is None or code not in LINKS:
        abort(404)
    log_click(code)
    return redirect(LINKS[code], code=302)

@app.route("/till")
def till():
    return render_template_string(TILL_PAGE, codes=sorted(LINKS), saved=request.args.get("saved"))

@app.route("/till/<code>", methods=["POST"])
def till_sale(code):
    code = clean(code)
    if code is None or code not in LINKS:
        abort(404)
    log_sale(code)
    return redirect(url_for("till", saved=code))

@app.route("/report")
def report_page():
    lines = report(clicks_by_code(), sales_by_code())
    return render_template_string(REPORT_PAGE, lines=lines)

