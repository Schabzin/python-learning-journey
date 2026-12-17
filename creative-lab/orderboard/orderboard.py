import sqlite3
from datetime import datetime, timezone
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
        source TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'preparing',
        created_at TEXT NOT NULL,
        ready_at TEXT,
        notified_at TEXT)""")
    return conn


def order_problem(name, items, source):
    if name == "":
        return "Please type the customer's name."
    if items == "":
        return "Please type what they ordered."
    if source not in SOURCES:
        return "Please choose where the order came from."
    return None


def add_order(name, phone, items, source):
    now = datetime.now(timezone.utc).isoformat()
    conn = db()
    cur = conn.execute(
        "INSERT INTO orders (name, phone, items, source, created_at) VALUES (?, ?, ?, ?, ?)",
        (name, phone, items, source, now))
    conn.commit()
    conn.close()
    return cur.lastrowid


def open_orders():
    conn = db()
    rows = conn.execute("SELECT * FROM orders WHERE status != 'collected' ORDER BY no").fetchall()
    conn.close()
    return rows


STAFF = """<!doctype html><meta name="viewport" content="width=device-width">
<title>Blue Gate Grill - staff</title>
<body style="font-family:Arial; background:#FBF6EE; color:#1B3A5C; max-width:600px; margin:20px auto">
<h1>Blue Gate Grill - new order</h1>
{% if problem %}<p style="color:#B00020"><b>{{ problem }}</b></p>{% endif %}
<form method="post" action="/">
  <p>Name <input name="name"></p>
  <p>Phone (optional) <input name="phone" type="tel"></p>
  <p>Order <input name="items"></p>
  <p>From <select name="source">
    {% for s in sources %}<option>{{ s }}</option>{% endfor %}</select></p>
  <button>Add order</button>
</form>
<h2>Open orders</h2>
{% for o in orders %}<p><b>#{{ o["no"] }}</b> {{ o["name"] }}: {{ o["items"] }}
  ({{ o["source"] }}) - {{ o["status"] }}</p>
{% else %}<p>No open orders.</p>{% endfor %}"""


@app.route("/", methods=["GET", "POST"])
def staff():
    problem = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        items = request.form.get("items", "").strip()
        source = request.form.get("source", "")
        problem = order_problem(name, items, source)
        if problem is None:
            add_order(name, phone, items, source)
            return redirect("/")
    return render_template_string(STAFF, problem=problem, sources=SOURCES, orders=open_orders())
    
    