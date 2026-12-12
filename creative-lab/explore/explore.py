from urllib.parse import quote
from flask import Flask, render_template_string

app = Flask(__name__)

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