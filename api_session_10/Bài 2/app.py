import os
import sqlite3
from contextlib import closing
from functools import wraps

import jwt
from flask import Flask, g, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman

app = Flask(__name__)
app.config["DEBUG"] = False

# (1) Secrets từ environment
JWT_SECRET = os.environ.get("JWT_SECRET", "dev-only-change-in-prod")
DB_PATH = os.environ.get("DATABASE_URL", "data.db")
REDIS_URI = os.environ.get("REDIS_URI", "redis://redis:6379")
FORCE_HTTPS = os.environ.get("FORCE_HTTPS", "false").lower() == "true"

# (2) HTTPS & Security Headers
Talisman(
    app,
    force_https=FORCE_HTTPS,
    strict_transport_security=True,
    content_security_policy={"default-src": "'none'"},
)


@app.after_request
def protect_sensitive(resp):
    if request.path.startswith("/items") or request.path == "/api/me":
        resp.cache_control.no_store = True
    return resp


# (3) Rate-limit: theo user_id (đã verify JWT) hoặc IP
def client_key():
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        try:
            claims = jwt.decode(
                auth[7:],
                JWT_SECRET,
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]},
            )
            return "u:" + str(claims["sub"])
        except (jwt.PyJWTError, KeyError):
            pass
    return "ip:" + get_remote_address()


limiter = Limiter(
    key_func=client_key,
    app=app,
    storage_uri=REDIS_URI,
    default_limits=["200/hour", "50/minute"],
    headers_enabled=True,
)


@app.errorhandler(429)
def too_many(e):
    return jsonify(error="too many requests"), 429


# (4) Decorator kiểm tra JWT
def jwt_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify(err="missing token"), 401
        try:
            g.user = jwt.decode(
                auth[7:],
                JWT_SECRET,
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]},
            )
        except jwt.PyJWTError:
            return jsonify(err="invalid token"), 401
        return f(*args, **kwargs)

    return wrapper


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, owner TEXT NOT NULL)"
        )
        conn.commit()


init_db()


@app.get("/healthz")
@limiter.exempt
def healthz():
    return jsonify(status="ok"), 200


@app.post("/items")
@limiter.limit("10/minute")
@jwt_required
def create_item():
    body = request.get_json(silent=True)
    name = body.get("name").strip() if isinstance(body, dict) and isinstance(body.get("name"), str) else None
    if not name or not 1 <= len(name) <= 64:
        return jsonify(err="invalid name"), 400

    # Parameterized query chống SQL Injection
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.execute(
            "INSERT INTO items (name, owner) VALUES (?, ?)",
            (name, g.user["sub"]),
        )
        conn.commit()
        item_id = cur.lastrowid

    return jsonify(id=item_id, name=name), 201


@app.get("/items/<int:item_id>")
@jwt_required
def get_item(item_id):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        row = conn.execute(
            "SELECT id, name, owner FROM items WHERE id = ?",
            (item_id,),
        ).fetchone()
    if row is None:
        return jsonify(err="not found"), 404
    # Kiểm tra BOLA (Object Level Authorization)
    if row[2] != g.user["sub"]:
        return jsonify(err="forbidden"), 403
    return jsonify(id=row[0], name=row[1]), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)