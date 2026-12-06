from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify, current_app
import bcrypt
import sqlite3
import datetime
import logging
from utils import get_db, login_required, owner_required, check_trial, taxi_should_be_working, prdp_expiring_soon
from km_rules import km_problem, parse_km
from where_is import last_seen_words, signal_is_stale

logger = logging.getLogger(__name__)
owner_bp = Blueprint("owner", __name__)

def _build_taxi_list(cursor, owner_id, today, week_ago):
    """
    Builds the enriched taxi list for one owner: base query + per-taxi
    weekly stats + PrDP warnings. Used by BOTH the dashboard page
    (server-rendered on load) and /api/taxis (JSON, for the live-refresh
    script) -- one function, so the two can never quietly drift apart.
    """
    cursor.execute("""
        SELECT t.id, t.plate, t.driver_name, t.status, t.current_km, t.next_service_km, t.prdp_expiry, t.weekend_letter, t.last_ping_at,
                COUNT(tr.id) as trips_today,
                COALESCE(dt.target_amount, 750) as target,
                COALESCE(dt.collected_amount, 0) as collected
        FROM taxis t
        LEFT JOIN trips tr ON t.id = tr.taxi_id
            AND DATE(tr.timestamp) = ?
        LEFT JOIN daily_targets dt ON t.id = dt.taxi_id
            AND dt.date = ?
        WHERE t.owner_id = ?
        GROUP BY t.id
    """, (today, today, owner_id))
    taxis = [dict(row) for row in cursor.fetchall()]  
                                                        

    for taxi in taxis:
        cursor.execute("""
            SELECT
              (SELECT COUNT(*) FROM trips
                WHERE taxi_id = ? AND DATE(timestamp) >= ?) AS week_trips,      -- trips: counted from trips
                (SELECT COALESCE(SUM(collected_amount), 0) FROM daily_targets
                 WHERE taxi_id = ? AND date >= ?) AS week_collected            -- cash: summed from the cash-up book
        """, (taxi["id"], week_ago, taxi["id"], week_ago))
        
        taxi_week = cursor.fetchone()
        taxi["week_trips"] = taxi_week["week_trips"]
        taxi["week_collected"] = taxi_week["week_collected"]
        taxi["active_this_weekend"] = taxi_should_be_working(taxi.get("weekend_letter"))
        raw_ping = taxi.pop("last_ping_at", None)
        taxi["last_seen"] = last_seen_words(raw_ping, datetime.datetime.now())
        taxi["signal_stale"] = signal_is_stale(raw_ping, datetime.datetime.now())

        if prdp_expiring_soon(taxi.get("prdp_expiry")):
            taxi["prdp_warning"] = f"PrDP expires {taxi['prdp_expiry']} - renew soon"
        elif taxi.get("prdp_expiry") and datetime.datetime.strptime(taxi["prdp_expiry"], "%Y-%m-%d").date() < datetime.date.today():
            taxi["prdp_warning"] = f"PrDP EXPIRED on {taxi['prdp_expiry']} - this is urgent"

    return taxis

def _fleet_totals(cursor, owner_id, since):
    """Trips and cash for ONE owner's taxis since a date.
    Counted in two separate subqueries, so trips can never multiply the cash."""
    cursor.execute("""
        SELECT
          (SELECT COUNT(*)
             FROM trips tr
             JOIN taxis t ON t.id = tr.taxi_id          -- trip -> its taxi -> its owner
             WHERE t.owner_id = ? AND DATE(tr.timestamp) >= ?) AS trips,
             (SELECT COALESCE(SUM(dt.collected_amount), 0)  -- COALESCE: no rows -> 0, not None
               FROM daily_targets dt
               JOIN taxis t ON t.id = dt.taxi_id            -- cash-up row -> its taxi -> its owner
               WHERE t.owner_id = ? AND dt.date >= ?) AS collected
    """, (owner_id, since, owner_id, since))
    row = cursor.fetchone()
    return row[0], row[1]

@owner_bp.route("/dashboard")
@login_required
def dashboard():
    if session["role"] == "marshall":
        return redirect(url_for("marshall.marshall"))
    if session["role"] == "driver":
        return redirect(url_for("driver.driver_dashboard"))
    if session["user"] == "sechaba_admin":
        return redirect(url_for("admin.admin_dashboard"))

    trial_active, days_remaining = check_trial(session["user"])
    if not trial_active:
        return redirect(url_for("trial_expired"))

    today = datetime.date.today().isoformat()
    week_ago = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    month_ago = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    conn = get_db()
    cursor = conn.cursor()

    taxis = _build_taxi_list(cursor, session["user_id"], today, week_ago)

    owner_id = session["user_id"]

    week_trips, week_collected = _fleet_totals(cursor, owner_id, week_ago)
    week_data = {"week_trips": week_trips, "week_collected": week_collected}

    month_trips, month_collected = _fleet_totals(cursor, owner_id, month_ago)
    month_data = {"month_trips": month_trips, "month_collected": month_collected}

    conn.close()
    return render_template("taxi_dashboard.html",
                           username=session["user"],
                           role=session["role"],
                           taxis=taxis,
                           today=today,
                           days_remaining=days_remaining,
                           week_data=week_data,
                           month_data=month_data)

@owner_bp.route("/api/taxis")
@login_required
def api_taxis():
    conn = get_db()
    cursor = conn.cursor()
    role = session.get("role")

    if role == "owner":
        today = datetime.date.today().isoformat()
        week_ago = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
        taxis = _build_taxi_list(cursor, session["user_id"], today, week_ago)

    elif role == "marshall":
        cursor.execute("SELECT platform_id FROM users WHERE username = ?", (session["user"],))
        row = cursor.fetchone()
        if row is None or row["platform_id"] is None:
            conn.close()
            current_app.logger.warning(
                "event=taxi_list_refused reason=no_platform user=%s", session["user"])
            return jsonify({"error": "Your account is not linked to a platform yet. Ask the admin to assign you."}), 403
        cursor.execute(
            "SELECT id, plate, driver_name FROM taxis WHERE platform_id = ? ORDER BY plate",
            (row["platform_id"],),
        )
        taxis = [dict(r) for r in cursor.fetchall()]

    elif role == "admin":
        cursor.execute("SELECT id, plate, driver_name FROM taxis ORDER BY plate")

    else:
        conn.close()
        current_app.logger.warning(
            "event=taxi_list_refused reason=role user=%s role=%s", session.get("user"), role)
        return jsonify({"error": "You don't have access to the taxi list."}), 403

    conn.close()
    return jsonify(taxis)
            

@owner_bp.route("/api/target", methods=["POST"])
@owner_required
def daily_target():
    amount = request.form.get("number")
    taxi_id = request.form.get("taxi_id")

    if not taxi_id or not amount:
        flash("Taxi and target amount are required", "error")
        return redirect(url_for("owner.dashboard"))

    today = datetime.date.today().isoformat()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM daily_targets WHERE taxi_id = ? AND date = ?", (taxi_id, today))
    existing = cursor.fetchone()

    if existing:
        cursor.execute("UPDATE daily_targets SET target_amount = ? WHERE taxi_id = ? AND date = ?",
                       (float(amount), taxi_id, today))
    else:
        cursor.execute("INSERT INTO daily_targets (taxi_id, date, target_amount) VALUES (?, ?, ?)",
                       (taxi_id, today, float(amount)))

    conn.commit()
    conn.close()
    flash("Target updated successfully", "success")
    return redirect(url_for("owner.dashboard"))


@owner_bp.route("/api/km", methods=["POST"])
@owner_required
def update_km():
    taxi_id = request.form.get("taxi_id")
    km_text = request.form.get("current_km", "")
    manual_next_service = request.form.get("next_service_km", "").strip()
    owner_id = session["user_id"]

    if not taxi_id:
        flash("Choose a taxi first.", "error")
        return redirect(url_for("owner.dashboard"))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT current_km, next_service_km FROM taxis WHERE id = ? AND owner_id = ?",
                   (taxi_id, owner_id))
    taxi = cursor.fetchone()
    if taxi is None:
        conn.close()
        flash("Taxi not found.", "error")
        return redirect(url_for("owner.dashboard"))

    current_km = taxi["current_km"] or None
    problem = km_problem(current_km, km_text)
    if problem:
        conn.close()
        flash(problem, "error")
        return redirect(url_for("owner.dashboard"))

    new_km = parse_km(km_text)

    if manual_next_service.isdigit():
        new_next_service = int(manual_next_service)
    else:
        current_next_service = taxi["next_service_km"] or 0
        if current_next_service == 0 or new_km >= current_next_service:
            new_next_service = new_km + 10000
        else:
            new_next_service = current_next_service

    cursor.execute("UPDATE taxis SET current_km = ?, next_service_km = ? WHERE id = ? AND owner_id = ?",
                   (new_km, new_next_service, taxi_id, owner_id))
    conn.commit()
    conn.close()
    flash("KM updated successfully", "success")
    return redirect(url_for("owner.dashboard"))
   

@owner_bp.route("/admin/taxis", methods=["GET"])
@owner_required
def manage_taxis():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.*, u.active as driver_active
        FROM taxis t
        LEFT JOIN users u ON t.driver_username = u.username
        WHERE t.owner_id = ?
    """, (session["user_id"],))
    taxis = [dict(row) for row in cursor.fetchall()]
    cursor.execute("SELECT * FROM platforms")
    platforms = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return render_template("taxi_admin_taxis.html", taxis=taxis, platforms=platforms)


@owner_bp.route("/admin/taxi/add", methods=["POST"])
@owner_required
def add_taxi():
    plate = request.form.get("plate", "").strip().upper()
    driver_name = request.form.get("driver_name", "").strip()
    driver_username = request.form.get("driver_username", "").strip().lower()
    password = request.form.get("password", "").strip()
    platform_id = request.form.get("platform_id")
    weekend_letter = request.form.get("weekend_letter") or None

    if not plate or not driver_name or not driver_username or not password or not platform_id:
        flash("All fields are required", "error")
        return redirect(url_for("owner.manage_taxis"))

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO taxis (plate, driver_name, driver_username, owner_id, platform_id, weekend_letter)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (plate, driver_name, driver_username, session["user_id"], platform_id, weekend_letter))
    except sqlite3.IntegrityError:
        logger.warning("event=duplicate_plate user=%s plate=%s", session["user"], plate)
        flash("Taxi plate already exists", "error")
        conn.close()
        return redirect(url_for("owner.manage_taxis"))

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    try:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (driver_username, hashed, "driver"))
    except sqlite3.IntegrityError:
        logger.warning("event=duplicate_plate user=%s plate=%s", session["user"], plate)
        flash("Username already taken", "error")
        conn.close()
        return redirect(url_for("owner.manage_taxis"))
    conn.commit()
    conn.close()
    return redirect(url_for("owner.manage_taxis"))


@owner_bp.route("/admin/taxi/<int:taxi_id>/reassign-driver", methods=["POST"])
@owner_required
def reassign_driver(taxi_id):
    new_driver_name = request.form.get("driver_name", "").strip()
    new_driver_username = request.form.get("driver_username", "").strip()
    new_password = request.form.get("password", "").strip()

    if not new_driver_name or not new_driver_username or not new_password:
        flash("All fields are required", "error")
        return redirect(url_for("owner.manage_taxis"))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM taxis WHERE id = ? AND owner_id = ?", (taxi_id, session["user_id"]))
    taxi = cursor.fetchone()
    if not taxi:
        conn.close()
        flash("Taxi not found", "error")
        return redirect(url_for("owner.manage_taxis"))

    hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt())
    try:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (new_driver_username, hashed, "driver"))
    except sqlite3.IntegrityError:
        flash("Username already taken", "error")
        conn.close()
        return redirect(url_for("owner.manage_taxis"))

    old_driver_username = taxi["driver_username"]
    cursor.execute("UPDATE taxis SET driver_name = ?, driver_username = ? WHERE id = ?",
                   (new_driver_name, new_driver_username, taxi_id))

    if old_driver_username:
        cursor.execute("UPDATE users SET active = 0 WHERE username = ?", (old_driver_username,))

    conn.commit()
    conn.close()
    flash("Driver reassigned successfully", "success")
    return redirect(url_for("owner.manage_taxis"))


@owner_bp.route("/admin/taxi/<int:taxi_id>/update-letter", methods=["POST"])
@owner_required
def update_weekend_letter(taxi_id):
    letter = request.form.get("weekend_letter")
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE taxis SET weekend_letter = ? WHERE id = ? AND owner_id = ?",
                   (letter, taxi_id, session["user_id"]))
    conn.commit()
    conn.close()
    flash("Weekend letter updated", "success")
    return redirect(url_for("owner.manage_taxis"))


@owner_bp.route("/admin/taxi/<int:taxi_id>/reset-driver-password", methods=["POST"])
@owner_required
def reset_driver_password(taxi_id):
    new_password = request.form.get("password", "").strip()
    if not new_password or len(new_password) < 6:
        flash("Password must be at least 6 characters", "error")
        return redirect(url_for("owner.manage_taxis"))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM taxis WHERE id = ? AND owner_id = ?", (taxi_id, session["user_id"]))
    taxi = cursor.fetchone()
    if not taxi or not taxi["driver_username"]:
        conn.close()
        flash("Taxi or driver not found", "error")
        return redirect(url_for("owner.manage_taxis"))

    hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt())
    cursor.execute("UPDATE users SET password = ? WHERE username = ?", (hashed, taxi["driver_username"]))
    conn.commit()
    conn.close()
    flash("Driver's password has been reset", "success")
    return redirect(url_for("owner.manage_taxis"))

@owner_bp.route("/admin/taxi/<int:taxi_id>/update-prdp", methods=["POST"])
@owner_required
def update_prdp_expiry(taxi_id):
    expiry_date = request.form.get("prdp_expiry")
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE taxis SET prdp_expiry = ? WHERE id = ? AND owner_id = ?",
                   (expiry_date, taxi_id, session["user_id"]))
    conn.commit()
    conn.close()
    flash("PrDP expiry date updated", "success")
    return redirect(url_for("owner.manage_taxis"))

