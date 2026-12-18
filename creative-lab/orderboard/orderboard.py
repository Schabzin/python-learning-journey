import sqlite3
from datetime import datetime, timezone
from urllib.parse import quote
from flask import Flask, redirect, render_template_string, request


app = Flask(__name__)
app.config["DB"] = "orders.db"
SOURCES = ["walk-in", "whatsapp", "app"]


def db():
    conn = sqlite3.connect(app.config["DB"])
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS orders (
        no INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        items TEXT NOT NULL,
        amount_cents INTEGER NOT NULL,
        source TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'preparing',
        created_at TEXT NOT NULL,
        ready_at TEXT,
        notified_at TEXT,
        collected_at TEXT)""")
    return conn


def to_cents(text):
    text = text.upper().replace("R", "").replace(" ", "")
    rands, dot, cents = text.partition(".")
    if dot == "":
        cents = "00"
    if not rands.isdecimal() or not cents.isdecimal() or len(cents) != 2:
        return None
    return int(rands) * 100 + int(cents)


def to_whatsapp(raw):
    digits = "".join(ch for ch in raw if ch.isdecimal())
    if digits.startswith("27") and len(digits) == 11:
        return digits
    if digits.startswith("0") and len(digits) == 10:
        return "27" + digits[1:]
    return None


def order_problem(name, phone, items, amount, source):
    if name == "":
        return "Please type the customer's name."
    if phone != "" and to_whatsapp(phone) is None:
        return "That phone number looks wrong. It needs 10 digits, like 073 123 4567."
    if items == "":
        return "Please type what they ordered."
    if amount is None or amount == 0:
        return "Please type the amount, like 45 or 45.50."
    if source not in SOURCES:
        return "Please choose where the order came from."
    return None


def add_order(name, phone, items, amount, source):
    now = datetime.now(timezone.utc).isoformat()
    conn = db()
    cur = conn.execute(
        """INSERT INTO orders (name, phone, items, amount_cents, source, created_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (name, to_whatsapp(phone), items, amount, source, now))
    conn.commit()
    conn.close()
    return cur.lastrowid

    

def open_orders():
    conn = db()
    rows = conn.execute("SELECT * FROM orders WHERE status != 'collected' ORDER BY no").fetchall()
    conn.close()
    return rows


def mark_ready(no):
    now = datetime.now(timezone.utc).isoformat()
    conn = db()
    conn.execute(
        "UPDATE orders SET status = 'ready', ready_at = ? WHERE no = ? AND status = 'preparing'",
        (now, no))
    conn.commit()
    conn.close()


def mark_notified(no):
    now = datetime.now(timezone.utc).isoformat()
    conn = db()
    conn.execute(
        "UPDATE orders SET notified_at = ? WHERE no = ? AND status = 'ready' AND notified_at IS NULL",
        (now, no))
    conn.commit()
    row = conn.execute("SELECT * FROM orders WHERE no = ?", (no,)).fetchone()
    conn.close()
    return row


def mark_collected(no):
    now = datetime.now(timezone.utc).isoformat()
    conn = db()
    conn.execute(
        "UPDATE orders SET status = 'collected', collected_at = ? WHERE no = ? AND status = 'ready'",
        (now, no))
    conn.commit()
    conn.close()


def today_total(status):
    conn = db()
    cents = conn.execute(
        """SELECT COALESCE(SUM(amount_cents), 0) FROM orders
           WHERE status = ? AND date(created_at, '+2 hours') = date('now', '+2 hours')""",
        (status,)).fetchone()[0]
    conn.close()
    return cents


def rand(cents):
    return f"R{cents // 100:,}.{cents % 100:02d}"
    
    

STAFF = """<!doctype html><meta name="viewport" content="width=device-width">
<title>Blue Gate Grill - staff</title>
<body style="font-family:Arial; background:#FBF6EE; color:#1B3A5C; max-width:600px; margin:20px auto">
<h1>Blue Gate Grill - new order</h1>
{% if problem %}<p style="color:#B00020"><b>{{ problem }}</b></p>{% endif %}
<form method="post" action="/">
  <p>Name <input name="name" value="{{ request.form.get('name', '') }}"></p>
  <p>Phone (optional) <input name="phone" type="tel" value="{{ request.form.get('phone', '') }}"></p>
  <p>Order <input name="items" value="{{ request.form.get('items', '') }}"></p>
  <p>Amount R <input name="amount" inputmode="decimal" value="{{ request.form.get('amount', '') }}"></p>
  <p>From <select name="source">
    {% for s in sources %}<option>{{ s }}</option>{% endfor %}</select></p>
  <button>Add order</button>
</form>
<h2>Open orders</h2>
{% for o in orders %}<p><b>#{{ o["no"] }}</b> {{ o["name"] }}: {{ o["items"] }}
  ({{ o["source"] }}) - {{ o["status"] }}</p>
  {% if o["status"] == "preparing" %}
  <form method="post" action="/ready/{{ o["no"] }}"><button>Ready</button></form>
  {% else %}
  {% if o["phone"] %}<form method="post" action="/tell/{{ o["no"] }}" target="_blank"><button>Tell on WhatsApp</button></form>{% endif %}
  <form method="post" action="/collected/{{ o["no"] }}"><button>Collected</button></form>
  {% endif %}
{% else %}<p>No open orders.</p>{% endfor %}"""


@app.route("/", methods=["GET", "POST"])
def staff():
    problem = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        items = request.form.get("items", "").strip()
        amount = to_cents(request.form.get("amount", ""))
        source = request.form.get("source", "")
        problem = order_problem(name, phone, items, amount, source)
        if problem is None:
            add_order(name, phone, items, amount, source)
            return redirect("/")
    return render_template_string(STAFF, problem=problem, sources=SOURCES, orders=open_orders())


@app.route("/ready/<int:no>", methods=["POST"])
def ready(no):
    mark_ready(no)
    return redirect("/")


@app.route("/tell/<int:no>", methods=["POST"])
def tell(no):
    row = mark_notified(no)
    if row is None or row["phone"] is None or row["status"] != "ready":
        return redirect("/")
    text = f"Hello {row['name']}, order #{no} is ready for collection at Blue Gate Grill."
    return redirect(f"https://wa.me/{row['phone']}?text={quote(text)}")


BOARD = """<!doctype html><meta http-equiv="refresh" content="5">
<title>Blue Gate Grill - board</title>
<body style="font-family:Arial; background:#1B3A5C; color:white; margin:0; display:flex; text-align:center">
<div style="width:50%"><h1 style="font-size:5vw">Preparing</h1>
{% for o in orders if o["status"] == "preparing" %}<span style="font-size:7vw; margin:0 2vw; display:inline-block">{{ o["no"] }}</span>{% endfor %}</div>
<div style="width:50%; min-height:100vh; background:#E8742A; color:#1B1B1B"><h1 style="font-size:5vw">Collect now</h1>
{% for o in orders if o["status"] == "ready" %}<span style="font-size:9vw; margin:0 2vw; display:inline-block"><b>{{ o["no"] }}</b></span>{% endfor %}</div>"""


@app.route("/board")
def board():
    return render_template_string(BOARD, orders=open_orders())


@app.route("/collected/<int:no>", methods=["POST"])
def collected(no):
    mark_collected(no)
    return redirect("/")


OWNER = """<!doctype html><meta name="viewport" content="width=device-width">
<title>Blue Gate Grill - today</title>
<body style="font-family:Arial; background:#FBF6EE; color:#1B3A5C; max-width:600px; margin:20px auto">
<h1>Today at Blue Gate Grill<h1>
<p style="font-size:1.4em">Money in (collected): <b>{{ money_in }}</b></p>
<p style="font-size:1.4em; color:#B00020">Cooked, not collected: <b>{{ waiting }}</b><br>
<small>Food that is made, but not paid for yet.</small></p>"""


@app.route("/owner")
def owner():
    return render_template_string(OWNER, money_in=rand(today_total("collected")),
                                  waiting=rand(today_total("ready")))
    
    