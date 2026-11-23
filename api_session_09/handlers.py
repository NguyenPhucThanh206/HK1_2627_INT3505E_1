import uuid


def v1_create_order(body):
    return {"order_id": str(uuid.uuid4())[:8],
            "account_id": body.get("account_id"),
            "schema": "v1"}


def v2_create_order(body):
    return {"id": str(uuid.uuid4()),
            "account": {"id": body.get("account_id")},
            "status": "created",
            "schema": "v2"}
