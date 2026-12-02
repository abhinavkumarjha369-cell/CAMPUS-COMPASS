import os
from functools import wraps

from flask import Flask, render_template, jsonify, request, session
from database import init_db, get_connection

app = Flask(__name__)
init_db()

# Needed for login sessions. Change both values before a real deployment.
app.secret_key = os.environ.get("SECRET_KEY", "campus-compass-dev-key")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# Only these two table names may ever be used in the admin routes.
TABLES = {"resources": "resources", "events": "events"}


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return jsonify({"error": "Admin login required."}), 401
        return view(*args, **kwargs)
    return wrapped


def read_fields():
    """Read name/category/description/location from JSON or a form."""
    data = request.get_json(silent=True) or request.form
    return [
        (data.get(field) or "").strip()
        for field in ("name", "category", "description", "location")
    ]


def submit_item(table):
    """Save a student submission as 'pending' (hidden until approved)."""
    name, category, description, location = read_fields()

    if not all([name, category, description, location]):
        return jsonify({"error": "Please fill in all fields."}), 400

    with get_connection() as connection:
        cursor = connection.execute(
            f"""
            INSERT INTO {table} (name, category, description, location, status)
            VALUES (?, ?, ?, ?, 'pending')
            """,
            (name, category, description, location),
        )
        row = connection.execute(
            f"SELECT * FROM {table} WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()

    return jsonify(dict(row)), 201


def list_approved(table):
    with get_connection() as connection:
        rows = connection.execute(
            f"SELECT * FROM {table} WHERE status = 'approved' ORDER BY id"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/admin")
def admin_page():
    return render_template("admin.html")


# ---------- Public API ----------

@app.route("/api/resources", methods=["GET", "POST"])
def get_resources():
    if request.method == "POST":
        return submit_item("resources")
    return list_approved("resources")


@app.route("/api/events", methods=["GET", "POST"])
def get_events():
    if request.method == "POST":
        return submit_item("events")
    return list_approved("events")


# ---------- Admin API ----------

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json(silent=True) or request.form
    if data.get("password") == ADMIN_PASSWORD:
        session["is_admin"] = True
        return jsonify({"ok": True})
    return jsonify({"error": "Wrong password."}), 401


@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("is_admin", None)
    return jsonify({"ok": True})


@app.route("/api/admin/status")
def admin_status():
    return jsonify({"is_admin": bool(session.get("is_admin"))})


@app.route("/api/admin/pending")
@admin_required
def admin_pending():
    result = {}
    with get_connection() as connection:
        for table in TABLES:
            rows = connection.execute(
                f"SELECT * FROM {table} WHERE status = 'pending' ORDER BY id"
            ).fetchall()
            result[table] = [dict(row) for row in rows]
    return jsonify(result)


@app.route("/api/admin/<kind>/<int:item_id>/<action>", methods=["POST"])
@admin_required
def admin_action(kind, item_id, action):
    if kind not in TABLES or action not in ("approve", "reject"):
        return jsonify({"error": "Not found."}), 404

    new_status = "approved" if action == "approve" else "rejected"
    with get_connection() as connection:
        cursor = connection.execute(
            f"UPDATE {TABLES[kind]} SET status = ? WHERE id = ?",
            (new_status, item_id),
        )
    if cursor.rowcount == 0:
        return jsonify({"error": "Item not found."}), 404
    return jsonify({"ok": True, "status": new_status}) 