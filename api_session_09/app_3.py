import logging
from datetime import datetime, timezone

from flask import Flask
from sunset import deprecate_at

logging.basicConfig(level=logging.WARNING)

app = Flask(__name__)
app.json.ensure_ascii = False

V1_SUNSET = datetime(2026, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
EXPIRED = datetime(2020, 1, 1, tzinfo=timezone.utc)


@app.route("/api/v1/users/<int:uid>")
@deprecate_at(V1_SUNSET, replacement="/api/v2/users")
def get_v1(uid):
    return {"id": uid, "full_name": "Nguyễn Văn A"}

@app.route("/api/v1/old/users/<int:uid>")
@deprecate_at(EXPIRED, replacement="/api/v2/users")
def get_v1_expired(uid):
    return {"id": uid, "full_name": "Nguyễn Văn A"}


if __name__ == "__main__":
    app.run(debug=True, port=5005)