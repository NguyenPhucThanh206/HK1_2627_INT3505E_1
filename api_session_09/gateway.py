import hashlib
import logging

from flask import request
from handlers import v1_create_order, v2_create_order

log = logging.getLogger("gateway")

V2_PERCENT = 5
V2_COHORTS = {"beta", "internal"}
V2_FORCE_ACCOUNTS = {"acct_42", "acct_99"}


def route_to_v2(body):
    cohort = request.headers.get("X-Cohort", "").lower()
    if cohort in V2_COHORTS:
        return True
    acct = (body or {}).get("account_id", "")
    if acct in V2_FORCE_ACCOUNTS:
        return True
    if V2_PERCENT <= 0:
        return False
    if V2_PERCENT >= 100:
        return True
    h = int(hashlib.md5(acct.encode()).hexdigest(), 16)
    return h % 100 < V2_PERCENT


def dispatch(body):
    body = body or {}
    if route_to_v2(body):
        log.info("route v2 acct=%s", body.get("account_id"))
        return "v2", v2_create_order(body)
    log.info("route v1 acct=%s", body.get("account_id"))
    return "v1", v1_create_order(body)
