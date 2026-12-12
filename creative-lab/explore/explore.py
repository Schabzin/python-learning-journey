import sqlite3
from datetime import datetime, timezone, timedelta
from urllib.parse import quote
from flask import Flask, render_template_string, abort, redirect, url_for

app = Flask(__name__)
app.config["DB"] = "explore.db"

DEMO_WA = "27732239762"

PLACES = {
    "lounge": {"name": "Sunset Groove Lounge", "kind": "Jazz & soul lounge",
               "area": "Sebokeng", "hours": "Thu-Sun 12:00-23:00",
               "line": "Live jazz on Sundays. Kitchen open till 21:00."},
    "carwash": {"name": "Shine and Wait Car Wash", "kind": "Car wash + coffee corner",
                "area": "Evaton", "hours": "Mon-Sat 07:00-18:00",
                "line": "Full wash R80. Wait inside with coffee and Wi-Fi."},
    "bnb": {"name": "Riverside Rest B&B", "kind": "Bed & breakfast",
            "area": "Vanderbijlpark", "hours": "Check-in from 14:00",
            "line": "4 rooms, breakfast included, 10 min from the river."},
}

PREFIX = {"lounge": "LNG", "carwash": "CAR", "bnb": "BNB"}
SOURCES = {"WA": "whatsapp", "FB": "facebook", "QR": "poster"}
SOURCE_WORDS = {"whatsapp": "WhatsApp", "facebook": "Facebook", "poster": "posters"}

CODES = {}
for place, p in PREFIX.items():
    for s, source in SOURCES.items():
        CODES[f"{p}-{s}"] = (place, source)


PAGE = """<!doctype html>
<html><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Explore Emfuleni (sample)</title>
<style>
body { font-family: sans-serif; margin: 16px; background: #FBF6EE; color: #1B3A5C; }
.card { background: white; border-radius: 12px; padding: 16px; margin: 12px 0; }
.visit { display: block; text-align: center; background: #E8742A; color: white;
         padding: 14px; border-radius: 8px; text-decoration: none; font-size: 1.2rem; }
.note { font-size: 0.85rem; }
</style></head><body>
<h1>Explore Emfuleni</h1>
<p class="note">SAMPLE by Separaka - all places are fictional.</p>
{% for key, p, wa in cards %}
<div class="card" id="{{ key }}">
  <h2>{{ p.name }}</h2>
  <p>{{ p.kind }} - {{ p.area }}</p>
  <p>{{ p.hours }}</p>
  <p>{{ p.line }}</p>
  <a class="visit" href="{{ wa }}">WhatsApp to visit</a>
</div>
{% endfor %}
</body></html>"""

def wa_link(place):
    text = f"Hi, I saw {place['name']} on Explore Emfuleni"
    return f"https://wa.me/{DEMO_WA}?text={quote(text)}"

@app.route("/")
def home():
    cards = [(key, p, wa_link(p)) for key, p in PLACES.items()]
    return render_template_string(PAGE, cards=cards)


def db():
    con = sqlite3.connect(app.config["DB"])
    con.execute("CREATE TABLE IF NOT EXISTS visits ("
                "id INTEGER PRIMARY KEY, code TEXT, place TEXT, source TEXT, at TEXT)")
    return con


def log_visit(code):
    place, source = CODES[code]
    con = db()
    with con:
        con.execute("INSERT INTO visits (code, place, source, at) VALUES (?, ?, ?, ?)",
                    (code, place, source, datetime.now(timezone.utc).isoformat()))
    con.close()


def count_visits(place):
    con = db()
    n = con.execute("SELECT COUNT(*) FROM visits WHERE place = ?", (place,)).fetchone()[0]
    con.close()
    return n


@app.route("/go/<code>")
def go(code):
    code = code.strip().upper()
    if code not in CODES:
        abort(404)
    log_visit(code)
    place = CODES[code][0]
    return redirect(url_for("home") + "#" + place)


def visits_by_place_source(days=7):
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    con = db()
    rows = con.execute("SELECT place, source, COUNT(*) FROM visits "
                       "WHERE at >= ? GROUP BY place, source", (since,)).fetchall()
    con.close()
    counts = {}
    for place, source, n in rows:
        if place not in counts:
            counts[place] = {}
        counts[place][source] = n
    return counts


def report_lines(counts):
    lines = []
    for place, info in PLACES.items():
        by_source = counts.get(place, {})
        total = sum(by_source.values())
        if total == 0:
            lines.append(f"{info['name']}: no visits yet")
            continue
        word = "visit" if total == 1 else "visits"
        parts = []
        for source in SOURCES.values():
            n = by_source.get(source, 0)
            if n > 0:
                parts.append(f"{n} from {SOURCE_WORDS[source]}")
        lines.append(f"{info['name']}: {total} {word} - " + ", ".join(parts))
    return lines


REPORT_PAGE = """<!doctype html>
<html><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body { font-family: sans-serif; margin: 16px; background: #FBF6EE; color: 1#B3A5C; }
li { background: white; border-radius: 8px; padding: 12px; margin: 8px 0; list-style: none; }
ul { padding: 0; }
li { font-size: 1.1rem; }
</style></head><body>
<h1>Visits - last 7 days</h1>
<p>SAMPLE by Separaka - fictional places.</p>
<ul>
{% for line in lines %}<li>{{ line }}</li>
{% endfor %}</ul>
</body></html>"""

@app.route("/report")
def report():
    lines = report_lines(visits_by_place_source())
    return render_template_string(REPORT_PAGE, lines=lines)
                               