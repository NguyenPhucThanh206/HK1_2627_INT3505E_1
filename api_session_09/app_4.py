from flask import Flask, jsonify, request
from gateway import dispatch

app = Flask(__name__)


@app.route("/orders", methods=["POST"])
def create_order():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or "account_id" not in body:
        return jsonify(error="JSON body với account_id là bắt buộc"), 400
    which, result = dispatch(body)
    resp = jsonify(result)
    resp.headers["X-Order-Handler"] = which
    resp.status_code = 201 if which == "v2" else 200
    return resp


if __name__ == "__main__":
    app.run(debug=True, port=5005)
