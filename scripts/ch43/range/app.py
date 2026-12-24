#!/usr/bin/env python3
"""app.py: the parts of Corvane that changed, for the capstone range.

ROLE=portal  the customer portal 2.16 with the returns feature
ROLE=api     the Partner API, version 2 (and what is left of 1)
FIXED=1      the state after the fixes, for the retest

Everything in here is made up for the lab: customers, shipments,
returns, bookings, accounts and keys (fixtures.json).
"""
import json
import os
import secrets
import traceback

from flask import Flask, jsonify, request
from werkzeug.serving import WSGIRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
FX = json.load(open(os.path.join(HERE, "fixtures.json")))
ROLE = os.environ.get("ROLE", "portal")
FIXED = os.environ.get("FIXED") == "1"
app = Flask(__name__)
WSGIRequestHandler.server_version = "corvane-edge"
WSGIRequestHandler.sys_version = ""

SESSIONS = {}
SHIPMENTS = {
    880101: dict(customer=9001, consignee="Test Consignee A",
                 address="1 Example Road, Port Halden",
                 status="delivered"),
    880202: dict(customer=9002, consignee="Test Consignee B",
                 address="2 Example Road, Port Halden",
                 status="delivered"),
}
RETURNS = {}
BOOKINGS = {"BK-TEST-0001": dict(
    partner="partner-test-1", price="148.00", pickup="2028-02-14",
    note="", status="booked")}
TRACK = {"TEST-0001": dict(consignee="Test Consignee B",
                           address="2 Example Road, Port Halden",
                           status="out for delivery")}


def user():
    tok = request.headers.get("Authorization", "")[7:]
    return SESSIONS.get(tok)


if ROLE == "portal":
    VERSION = "2.16.3" if FIXED else "2.16.2"

    @app.get("/health")
    def health():
        return jsonify(service="portal", version=VERSION)

    @app.post("/api/login")
    def login():
        body = request.get_json(force=True, silent=True) or {}
        acc = FX["accounts"].get(body.get("email", ""))
        if not acc or acc["password"] != body.get("password"):
            return jsonify(error="sign-in failed"), 401
        tok = secrets.token_hex(16)
        SESSIONS[tok] = acc
        return jsonify(token=tok, customer=acc["customer"])

    @app.get("/api/shipments/<int:n>")
    def shipment(n):
        u = user()
        if not u:
            return jsonify(error="sign in first"), 401
        s = SHIPMENTS.get(n)
        if not s or s["customer"] != u["customer"]:
            return jsonify(error="not found"), 404
        return jsonify(shipment=n, **s)

    @app.post("/api/returns")
    def new_return():
        u = user()
        if not u:
            return jsonify(error="sign in first"), 401
        body = request.get_json(force=True, silent=True) or {}
        n = body.get("shipment")
        s = SHIPMENTS.get(n)
        if not s or s["customer"] != u["customer"]:
            return jsonify(error="not found"), 404
        for rid, r in RETURNS.items():
            if r["shipment"] == n:
                return jsonify({"return": rid})
        rid = 31001 + len(RETURNS)
        RETURNS[rid] = dict(shipment=n, customer=u["customer"],
                            sender=s["consignee"], address=s["address"],
                            reason=str(body.get("reason", ""))[:80],
                            label=f"labels/{rid}.pdf")
        return jsonify({"return": rid}), 201

    @app.get("/api/returns/<rid>")
    def get_return(rid):
        u = user()
        if not u:
            return jsonify(error="sign in first"), 401
        try:
            r = RETURNS.get(int(rid))
        except ValueError:
            if FIXED:
                return jsonify(error="bad request"), 400
            trace = traceback.format_exc().strip().split("\n")
            return jsonify(
                error="ValueError", trace=trace[-3:],
                settings=dict(DEBUG=True, ENV="production",
                              LABEL_BUCKET="corvane-returns-labels",
                              DB_HOST="db01.corvane.example")), 500
        if not r or (FIXED and r["customer"] != u["customer"]):
            return jsonify(error="not found"), 404
        return jsonify({"return": int(rid), **r})

if ROLE == "api":
    def partner():
        return FX["api_keys"].get(request.headers.get("X-API-Key", ""))

    @app.get("/")
    def root():
        return jsonify(service="partner-api", versions=["v2"])

    @app.get("/v2/bookings/<bid>")
    def booking(bid):
        p = partner()
        if not p:
            return jsonify(error="API key missing or unknown"), 401
        b = BOOKINGS.get(bid)
        if not b or b["partner"] != p:
            return jsonify(error="not found"), 404
        return jsonify(booking=bid, **b)

    @app.patch("/v2/bookings/<bid>")
    def change(bid):
        p = partner()
        if not p:
            return jsonify(error="API key missing or unknown"), 401
        b = BOOKINGS.get(bid)
        if not b or b["partner"] != p:
            return jsonify(error="not found"), 404
        body = request.get_json(force=True, silent=True) or {}
        for k in body:
            if FIXED and k not in ("pickup", "note"):
                return jsonify(error=f"field not allowed: {k}"), 422
        for k, v in body.items():
            if k in b and k != "partner":
                b[k] = str(v)
        return jsonify(booking=bid, **b)

    @app.get("/v1/track")
    def track():
        if FIXED:
            return jsonify(error="version 1 was switched off on "
                                 "30 September 2027"), 410
        t = TRACK.get(request.args.get("ref", ""))
        if not t:
            return jsonify(error="unknown reference"), 404
        return jsonify(ref=request.args["ref"], **t)

if __name__ == "__main__":
    import logging
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    app.run(host="0.0.0.0", port=8080)
