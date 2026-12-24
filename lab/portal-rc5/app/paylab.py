"""paylab.py: the payment provider's test mode, at pay.lab.test. It
stands in for the card payment service the shop uses; in test mode,
nobody pays anything, and the payment page has two buttons, one that
succeeds and one that fails. LAB ONLY.

  POST /v1/sessions   (the shop, with its test key) starts a payment
  GET  /pay/ID        the payment page
  POST /pay/ID        result=success or result=failure: on success,
                      calls the shop's webhook, signed, then sends the
                      customer back to the shop either way
"""
import hashlib
import hmac
import html
import json
import os
import secrets
import urllib.request

from flask import Flask, Response, abort, jsonify, redirect, request

app = Flask(__name__)
KEY = os.environ["PAY_KEY"]
SECRET = os.environ["PAY_WEBHOOK_SECRET"].encode()
SESSIONS = {}


@app.post("/v1/sessions")
def new_session():
    if request.headers.get("Authorization") != f"Bearer {KEY}":
        return jsonify(error="Invalid API key"), 401
    body = request.get_json()
    sid = "ps_test_" + secrets.token_hex(8)
    SESSIONS[sid] = body
    return jsonify(id=sid, url=f"https://pay.lab.test/pay/{sid}")


@app.get("/pay/<sid>")
def pay_page(sid):
    s = SESSIONS.get(sid) or abort(404)
    return Response(
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<title>Test payment</title></head><body style='font:16px "
        "system-ui;margin:40px'><p style='background:#fe9;padding:8px'>"
        "TEST MODE: no money moves</p><h1>Pay Corvane Supplies</h1>"
        f"<p>{html.escape(s['reference'])}: EUR "
        f"{html.escape(s['amount_eur'])}</p><form method='post'>"
        "<button name='result' value='success'>Pay (test)</button> "
        "<button name='result' value='failure'>Fail (test)</button>"
        "</form></body></html>", mimetype="text/html")


@app.post("/pay/<sid>")
def pay(sid):
    s = SESSIONS.get(sid) or abort(404)
    result = "success" if request.form.get("result") == "success" \
        else "failure"
    if result == "success":
        event = json.dumps({"type": "payment.succeeded", "session": sid,
                            "amount_eur": s["amount_eur"]}).encode()
        sig = hmac.new(SECRET, event, hashlib.sha256).hexdigest()
        req = urllib.request.Request(
            s["webhook_url"], data=event, method="POST",
            headers={"Content-Type": "application/json",
                     "X-Pay-Signature": sig})
        try:
            urllib.request.urlopen(req, timeout=5).read()
        except Exception:
            pass                 # a real provider would retry
    return redirect(f"{s['return_url']}&result={result}", 303)
