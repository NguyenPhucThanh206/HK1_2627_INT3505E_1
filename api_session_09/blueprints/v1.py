from flask import Blueprint
from .users_data import get_user

bp = Blueprint("v1", __name__)

@bp.after_request
def add_sunset_header(response):
    response.headers["Sunset"] = "Sat, 01 Jan 2028 00:00:00 GMT"
    response.headers["Deprecation"] = "true"
    response.headers["Link"] = '</api/v2/users>; rel="successor-version"'
    return response

@bp.route("/users/<int:uid>")
def get(uid):
    u = get_user(uid)
    if not u:
        return {"error": "nf"}, 404
    return {
        "id": uid,
        "full_name": f"{u['first_name']} {u['last_name']}",
        "email": u["email"]
    }