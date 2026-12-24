"""portal-app: Corvane's customer portal, as described in Priya's
design note v1.0 (scripts/ch09/portal-design.md).

LAB ONLY. This is a deliberately imperfect application for the web
testing chapters. It contains the weaknesses that Chapter 9's threat
model predicted, among others. Never deploy it anywhere but the lab.

2.15.0-rc1 (Chapter 17): Wednesday's fixes, plus four new features:
shipment search and sorting, the public tracking page (tracking data
in Amazon DocumentDB; MongoDB in the lab), booking file upload, and
the support carrier check.
"""
import base64
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import smtplib
import socket
import struct
import time
import xml.sax
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from urllib.parse import urlencode
from xml.sax.handler import ContentHandler, feature_external_ges

import bcrypt
import pymongo
import pymysql
from flask import (Flask, g, jsonify, redirect, render_template,
                   request)

import s3sig

VERSION = "2.15.0-rc2"
SESSION_COOKIE = "portal_session"
SESSION_HOURS = 12
RESET_HOURS = 24
INVOICE_LINK_SECONDS = 7 * 24 * 3600
PUBLIC_URL = "https://portal.corvane.example"
S3_HOST = "s3.lab.test"
BUCKET = "corvane-portal-invoices"
IDP = "https://login.lab.test/7f3a2c1e-5b4d-4e8f-9a6b-1c2d3e4f5a6b"
CLIENT_ID = "3c9d8e7f-2a1b-4c5d-8e9f-0a1b2c3d4e5f"
ISSUER = f"{IDP}/v2.0"
# The IdP's public signing keys, copied from its jwks_uri at deploy
# time (the app servers have no route to the internet).
IDP_JWKS = json.load(open(os.path.join(os.path.dirname(__file__),
                                       "idp_jwks.json")))
# 2.15: carriers' Partner API keys, from the deployment's secrets.
PARTNER_KEYS = json.loads(os.environ.get("PARTNER_KEYS", "{}"))
STATUSES = ("booked", "in_transit", "delayed", "delivered")

app = Flask(__name__)
app.json.sort_keys = False


# --- database -------------------------------------------------------

def db():
    if "db" not in g:
        g.db = pymysql.connect(
            host=os.environ.get("DB_HOST", "10.10.72.30"),
            user=os.environ.get("DB_USER", "portal"),
            password=os.environ["DB_PASSWORD"],
            database="portal", autocommit=True,
            cursorclass=pymysql.cursors.DictCursor)
    return g.db


# Tracking events: Amazon DocumentDB in production (MongoDB API).
_docdb = None


def docdb():
    global _docdb
    if _docdb is None:
        _docdb = pymongo.MongoClient(
            os.environ.get("DOCDB_URL", "mongodb://10.10.72.35:27017/"),
            serverSelectionTimeoutMS=3000)["tracking"]
    return _docdb


@app.teardown_appcontext
def close_db(exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def query(sql, args=(), one=False):
    with db().cursor() as cur:
        cur.execute(sql, args)
        rows = cur.fetchall()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    with db().cursor() as cur:
        cur.execute(sql, args)
        return cur.lastrowid


def execute_count(sql, args=()):
    with db().cursor() as cur:
        return cur.execute(sql, args)


# --- helpers --------------------------------------------------------

def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def totp(secret, at=None):
    """RFC 6238 code: 6 digits, 30-second steps, HMAC-SHA1."""
    key = base64.b32decode(secret.upper() + "=" * (-len(secret) % 8))
    step = int((at or time.time()) // 30)
    mac = hmac.new(key, struct.pack(">Q", step), hashlib.sha1).digest()
    off = mac[-1] & 0x0F
    code = struct.unpack(">I", mac[off:off + 4])[0] & 0x7FFFFFFF
    return f"{code % 1000000:06d}"


def public_user(u):
    return {"id": u["id"], "email": u["email"], "name": u["name"],
            "role": u["role"], "customer_id": u["customer_id"],
            "company": u.get("company"), "mfa": bool(u["totp_secret"])}


def current_user():
    sid = request.cookies.get(SESSION_COOKIE)
    if not sid:
        return None
    return query(
        "SELECT u.*, c.name AS company FROM sessions s"
        " JOIN users u ON u.id = s.user_id"
        " LEFT JOIN customers c ON c.id = u.customer_id"
        " WHERE s.id = %s AND s.expires_at > UTC_TIMESTAMP()"
        " AND u.active = 1", (sid,), one=True)


def login_required(roles=None):
    def wrap(fn):
        def inner(*a, **kw):
            user = current_user()
            if user is None:
                return jsonify(error="Not signed in"), 401
            if roles and user["role"] not in roles:
                return jsonify(error="Forbidden"), 403
            g.user = user
            return fn(*a, **kw)
        inner.__name__ = fn.__name__
        return inner
    return wrap


def send_mail(to, subject, body):
    msg = EmailMessage()
    msg["From"] = "Corvane Portal <no-reply@corvane.example>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP(os.environ.get("SMTP_HOST", "10.10.72.40"),
                      25, timeout=5) as s:
        s.send_message(msg)


@app.after_request
def headers(resp):
    # 2.15: customers' ERP dashboards call the API from their own
    # sites, so the API answers cross-origin requests from any origin.
    origin = request.headers.get("Origin")
    if origin and request.path.startswith("/api/"):
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Access-Control-Allow-Credentials"] = "true"
        resp.headers["Vary"] = "Origin"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Strict-Transport-Security"] = "max-age=31536000"
    if request.path.startswith("/static/"):
        resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    elif request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    else:
        resp.headers["Cache-Control"] = "no-cache"
    return resp


# --- the single-page app --------------------------------------------

@app.get("/track")
def track_page():
    # 2.15: public tracking page for consignees (no sign-in).
    return render_template("track.html", version=VERSION)


@app.get("/t")
def short_link():
    """2.15: short link in delivery emails: /t?ref=CVN-2612-06347."""
    ref = request.args.get("ref", "")
    if re.fullmatch(r"CVN-\d{4}-\d{5}", ref):
        return redirect("/track?" + urlencode({"ref": ref}))
    return (f"<!DOCTYPE html><title>Corvane</title><h1>Unknown tracking"
            f" link</h1><p>{ref} isn't a Corvane reference. Check the"
            f" link in your email.</p>"), 404


@app.route("/api/<path:path>", methods=["OPTIONS"])
def preflight(path):
    resp = app.make_response(("", 204))
    resp.headers["Access-Control-Allow-Methods"] = ("GET, POST, PUT,"
                                                    " DELETE")
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Max-Age"] = "600"
    return resp


@app.post("/csp-report")
def csp_report():
    """Browsers post Content Security Policy violations here."""
    report = request.get_json(force=True, silent=True) or {}
    r = report.get("csp-report", report)
    print("CSP violation:", json.dumps({
        k: r.get(k) for k in ("document-uri", "violated-directive",
                              "blocked-uri", "script-sample")}),
          flush=True)
    return "", 204


@app.route("/")
@app.route("/reset")
def index():
    return render_template("index.html", version=VERSION)


@app.route("/api/health")
def health():
    return jsonify(status="ok", version=VERSION)


# --- sign-in and sessions -------------------------------------------

def new_session(user):
    sid = secrets.token_urlsafe(32)
    execute("INSERT INTO sessions (id, user_id, created_at, expires_at,"
            " ip, user_agent) VALUES (%s, %s, %s, %s, %s, %s)",
            (sid, user["id"], now(),
             now() + timedelta(hours=SESSION_HOURS),
             request.headers.get("X-Forwarded-For", request.remote_addr),
             request.headers.get("User-Agent", "")[:200]))
    execute("UPDATE users SET last_login = %s WHERE id = %s",
            (now(), user["id"]))
    return sid


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    user = query("SELECT * FROM users WHERE email = %s AND active = 1"
                 " AND auth = 'password'", (email,), one=True)
    ok = user is not None and bcrypt.checkpw(
        str(data.get("password", "")).encode(),
        user["password_hash"].encode())
    if not ok:
        return jsonify(error="Invalid email or password"), 401
    if user["totp_secret"]:
        code = str(data.get("code", ""))
        if not code:
            return jsonify(error="Code required", mfa=True), 401
        if not hmac.compare_digest(code, totp(user["totp_secret"])):
            return jsonify(error="Invalid code", mfa=True), 401
    sid = new_session(user)
    user["company"] = (query("SELECT name FROM customers WHERE id = %s",
                             (user["customer_id"],), one=True)
                       or {}).get("name")
    resp = jsonify(user=public_user(user))
    resp.set_cookie(SESSION_COOKIE, sid, max_age=SESSION_HOURS * 3600,
                    httponly=True, secure=True, samesite="Lax")
    return resp


@app.post("/api/logout")
def logout():
    sid = request.cookies.get(SESSION_COOKIE)
    if sid:
        execute("DELETE FROM sessions WHERE id = %s", (sid,))
    resp = jsonify(ok=True)
    resp.delete_cookie(SESSION_COOKIE, secure=True, httponly=True,
                       samesite="Lax")
    return resp


@app.get("/api/me")
@login_required()
def me():
    return jsonify(user=public_user(g.user))


# --- shipments ------------------------------------------------------

SHIPMENT_COLUMNS = ("s.ref, s.origin, s.destination, s.carrier,"
                    " s.status, s.note, s.updated_at")
SORTS = {"ref": "s.ref", "destination": "s.destination",
         "carrier": "s.carrier", "status": "s.status",
         "updated_at": "s.updated_at"}


@app.get("/api/shipments")
@login_required(("user", "admin"))
def shipments():
    sql = ("SELECT " + SHIPMENT_COLUMNS + " FROM shipments s"
           " WHERE s.customer_id = %s")
    args = [g.user["customer_id"]]
    if request.args.get("status"):
        sql += " AND s.status = %s"
        args.append(request.args["status"])
    # 2.15: search by reference or destination, and sort by a column.
    q = request.args.get("q", "")
    if q:
        sql += " AND (s.ref LIKE %s OR s.destination LIKE %s)"
        args += [f"%{q}%", f"%{q}%"]          # the text is a parameter
    # A column name can't be a placeholder, so map the allowed names
    # to the SQL the server writes; anything else is refused.
    sort = SORTS.get(request.args.get("sort", "updated_at"))
    if sort is None:
        return jsonify(error="sort must be one of: " +
                       ", ".join(SORTS)), 400
    order = "ASC" if request.args.get("dir") == "asc" else "DESC"
    sql += f" ORDER BY {sort} {order}"
    rows = query(sql, args)
    for r in rows:
        r["updated_at"] = r["updated_at"].isoformat() + "Z"
    return jsonify(shipments=rows)


@app.get("/api/shipments/<ref>")
@login_required(("user", "admin"))
def shipment(ref):
    row = query("SELECT " + SHIPMENT_COLUMNS + " FROM shipments s"
                " WHERE s.ref = %s AND s.customer_id = %s",
                (ref, g.user["customer_id"]), one=True)
    if row is None:
        return jsonify(error="Not found"), 404
    row["updated_at"] = row["updated_at"].isoformat() + "Z"
    return jsonify(shipment=row)


# Version 2.13 had an "Export" button on the shipments page. 2.14 moved
# exports to the monthly email and took the button away, but some
# customers' scripts still call this. Support staff add customer_id
# to export a customer's shipments for them.
@app.get("/api/export")
@login_required(("user", "admin", "support"))
def export():
    fmt = request.args.get("format", "")
    if fmt not in ("csv", "json"):
        return jsonify(error="format must be csv or json"), 400
    cid = g.user["customer_id"]
    if g.user["role"] == "support":           # F21: support staff only
        cid = request.args.get("customer_id", cid)
    rows = query("SELECT s.customer_id, " + SHIPMENT_COLUMNS +
                 " FROM shipments s WHERE s.customer_id = %s"
                 " ORDER BY s.ref", (cid,))
    for r in rows:
        r["updated_at"] = r["updated_at"].isoformat() + "Z"
    if fmt == "json":
        return jsonify(shipments=rows)
    cols = ["customer_id", "ref", "origin", "destination", "carrier",
            "status", "note", "updated_at"]
    lines = [",".join(cols)] + [",".join(
        '"' + str(r[c] or "").replace('"', '""') + '"' if c == "note"
        else str(r[c]) for c in cols) for r in rows]
    return ("\n".join(lines) + "\n", 200,
            {"Content-Type": "text/csv; charset=utf-8",
             "Content-Disposition":
                 f"attachment; filename=shipments-{cid}.csv"})


# --- invoices -------------------------------------------------------

@app.get("/api/invoices")
@login_required(("user", "admin"))
def invoices():
    rows = query("SELECT id, number, issued_on, amount_cents, currency,"
                 " status FROM invoices WHERE customer_id = %s"
                 " ORDER BY issued_on DESC", (g.user["customer_id"],))
    for r in rows:
        r["issued_on"] = r["issued_on"].isoformat()
        r["pdf"] = f"/api/invoices/{r['id']}/pdf"
    return jsonify(invoices=rows)


@app.get("/api/invoices/<int:invoice_id>/pdf")
@login_required(("user", "admin"))
def invoice_pdf(invoice_id):
    # "Checks the user may see the invoice" (design note, flow 5).
    inv = query("SELECT * FROM invoices WHERE id = %s"
                " AND customer_id = %s",
                (invoice_id, g.user["customer_id"]), one=True)
    if inv is None:
        return jsonify(error="Not found"), 404
    return redirect(s3sig.presign(S3_HOST, f"/{BUCKET}/{inv['s3_key']}",
                                  INVOICE_LINK_SECONDS), 302)


# --- a customer admin's own users -----------------------------------

@app.get("/api/company/users")
@login_required(("admin",))
def company_users():
    rows = query("SELECT u.*, c.name AS company FROM users u"
                 " LEFT JOIN customers c ON c.id = u.customer_id"
                 " WHERE u.customer_id = %s AND u.active = 1"
                 " ORDER BY u.id", (g.user["customer_id"],))
    return jsonify(users=[public_user(u) for u in rows])


@app.post("/api/company/users")
@login_required(("admin",))
def add_company_user():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    if "@" not in email or not data.get("name"):
        return jsonify(error="Name and email are required"), 400
    if query("SELECT id FROM users WHERE email = %s", (email,), one=True):
        return jsonify(error="That email address is already in use"), 409
    customer_id = g.user["customer_id"]       # always the admin's own
    role = data.get("role", "user")
    if role not in ("user", "admin"):
        return jsonify(error="role must be user or admin"), 400
    uid = execute("INSERT INTO users (email, name, role, customer_id,"
                  " auth, password_hash, created_at) VALUES"
                  " (%s, %s, %s, %s, 'password', %s, %s)",
                  (email, data["name"], role, customer_id,
                   bcrypt.hashpw(secrets.token_bytes(16),
                                 bcrypt.gensalt(12)).decode(), now()))
    issue_reset(uid, email, welcome=True)
    return jsonify(user={"id": uid, "email": email, "role": role,
                         "customer_id": customer_id}), 201


@app.delete("/api/company/users/<int:user_id>")
@login_required(("admin",))
def remove_company_user(user_id):
    target = query("SELECT * FROM users WHERE id = %s AND customer_id = %s",
                   (user_id, g.user["customer_id"]), one=True)
    if target is None:
        return jsonify(error="Not found"), 404
    execute("UPDATE users SET active = 0 WHERE id = %s", (user_id,))
    execute("DELETE FROM sessions WHERE user_id = %s", (user_id,))
    return jsonify(ok=True)


# --- password reset -------------------------------------------------

def issue_reset(user_id, email, welcome=False):
    token = secrets.token_hex(16)
    execute("INSERT INTO password_resets (token, user_id, created_at,"
            " expires_at) VALUES (%s, %s, %s, %s)",
            (token, user_id, now(), now() + timedelta(hours=RESET_HOURS)))
    link = f"{PUBLIC_URL}/reset?token={token}"
    if welcome:
        subject = "Your Corvane portal account"
        body = f"An account has been created for you.\n\nSet your " \
               f"password here (valid for 24 hours):\n{link}\n"
    else:
        subject = "Reset your Corvane portal password"
        body = f"Someone asked to reset the password for {email}.\n\n" \
               f"Use this link within 24 hours:\n{link}\n\nIf it " \
               f"wasn't you, ignore this email.\n"
    send_mail(email, subject, body)


@app.post("/api/password-reset")
def password_reset():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    user = query("SELECT id FROM users WHERE email = %s AND active = 1"
                 " AND auth = 'password'", (email,), one=True)
    if user is None:
        return jsonify(error="No account with that email address"), 404
    issue_reset(user["id"], email)
    return jsonify(message="We've sent you an email with a link.")


@app.post("/api/password-reset/confirm")
def password_reset_confirm():
    data = request.get_json(silent=True) or {}
    row = query("SELECT * FROM password_resets WHERE token = %s"
                " AND expires_at > UTC_TIMESTAMP() AND used_at IS NULL",
                (str(data.get("token", "")),), one=True)
    if row is None:
        return jsonify(error="This link has expired"), 400
    password = str(data.get("password", ""))
    if len(password) < 12:
        return jsonify(error="Use at least 12 characters"), 400
    execute("UPDATE users SET password_hash = %s WHERE id = %s",
            (bcrypt.hashpw(password.encode(), bcrypt.gensalt(12)).decode(),
             row["user_id"]))
    # Spend every open link for this user, not just this one, and end
    # every session: whoever had the old password is signed out.
    execute("UPDATE password_resets SET used_at = %s"
            " WHERE user_id = %s AND used_at IS NULL",
            (now(), row["user_id"]))
    execute("DELETE FROM sessions WHERE user_id = %s",
            (row["user_id"],))
    return jsonify(ok=True)


# --- Corvane staff --------------------------------------------------

@app.get("/admin/login")
def admin_login():
    state, nonce = secrets.token_urlsafe(16), secrets.token_urlsafe(16)
    params = {"client_id": CLIENT_ID, "response_type": "id_token",
              "redirect_uri": f"{PUBLIC_URL}/admin/callback",
              "response_mode": "form_post",
              "scope": "openid profile email",
              "state": state, "nonce": nonce}
    resp = redirect(f"{IDP}/oauth2/v2.0/authorize?" + urlencode(params))
    for name, value in (("admin_state", state),
                        ("admin_nonce", nonce)):
        resp.set_cookie(name, value, max_age=600, httponly=True,
                        secure=True, samesite="None")
    return resp


def b64url_decode(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def rs256_valid(signing_input, signature, jwk):
    """Check an RS256 signature (RSASSA-PKCS1-v1_5, SHA-256)."""
    n = int.from_bytes(b64url_decode(jwk["n"]), "big")
    e = int.from_bytes(b64url_decode(jwk["e"]), "big")
    k = (n.bit_length() + 7) // 8
    if len(signature) != k:
        return False
    em = pow(int.from_bytes(signature, "big"), e, n).to_bytes(k, "big")
    t = (bytes.fromhex("3031300d060960864801650304020105000420") +
         hashlib.sha256(signing_input).digest())
    return hmac.compare_digest(
        em, b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t)


def check_id_token(token, nonce):
    """Return the token's claims if it's a valid staff ID token.
    Written for 2.12 by the contractor who added staff SSO."""
    try:
        head, body, sig = token.split(".")
        header = json.loads(b64url_decode(head))
        claims = json.loads(b64url_decode(body))
    except ValueError:
        return None
    jwk = next((k for k in IDP_JWKS["keys"]
                if k["kid"] == header.get("kid")), None)
    if header.get("alg") != "RS256" or jwk is None or not rs256_valid(
            f"{head}.{body}".encode(), b64url_decode(sig), jwk):
        return None
    if claims.get("iss") != ISSUER or claims.get("aud") != CLIENT_ID:
        return None
    if not claims.get("exp") or claims["exp"] < time.time():
        return None
    sent = str(claims.get("nonce", ""))
    if not nonce or not hmac.compare_digest(sent, nonce):
        return None
    return claims


@app.post("/admin/callback")
def admin_callback():
    if not request.form.get("state") or \
            request.form.get("state") != request.cookies.get("admin_state"):
        return jsonify(error="Sign-in failed (state)"), 400
    claims = check_id_token(request.form.get("id_token", ""),
                            request.cookies.get("admin_nonce", ""))
    if claims is None:
        return jsonify(error="Sign-in failed (ID token)"), 401
    if "Portal.Support" not in claims.get("roles", []):
        return jsonify(error="You don't have access to the portal"), 403
    user = query("SELECT * FROM users WHERE email = %s AND auth = 'sso'"
                 " AND role = 'support' AND active = 1",
                 (str(claims.get("preferred_username", "")).lower(),),
                 one=True)
    if user is None:
        return jsonify(error="No portal account for this user"), 403
    resp = redirect("/#/admin", 302)
    resp.set_cookie(SESSION_COOKIE, new_session(user),
                    max_age=SESSION_HOURS * 3600, httponly=True,
                    secure=True, samesite="Lax")
    for name in ("admin_state", "admin_nonce"):
        resp.delete_cookie(name, secure=True, httponly=True,
                           samesite="None")
    return resp


@app.get("/api/admin/customers")
@login_required(("support",))
def admin_customers():
    return jsonify(customers=query(
        "SELECT id, name, country FROM customers ORDER BY name"))


@app.get("/api/admin/customers/search")
@login_required(("support",))
def admin_customer_search():
    q = "%" + request.args.get("q", "") + "%"
    return jsonify(customers=query(
        "SELECT c.id, c.name, c.country, COUNT(u.id) AS users"
        " FROM customers c LEFT JOIN users u ON u.customer_id = c.id"
        " WHERE c.name LIKE %s GROUP BY c.id ORDER BY c.name", (q,)))


@app.get("/api/admin/customers/<int:cid>/users")
@login_required(("support",))
def admin_customer_users(cid):
    rows = query("SELECT u.*, c.name AS company FROM users u"
                 " LEFT JOIN customers c ON c.id = u.customer_id"
                 " WHERE u.customer_id = %s ORDER BY u.id", (cid,))
    return jsonify(users=[public_user(u) for u in rows])


@app.post("/api/admin/users/<int:uid>/reset-mfa")
@login_required(("support",))
def admin_reset_mfa(uid):
    execute("UPDATE users SET totp_secret = NULL WHERE id = %s", (uid,))
    return jsonify(ok=True)


HOSTNAME = re.compile(
    r"[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?")


@app.post("/api/admin/tools/carrier-check")
@login_required(("support",))
def carrier_check():
    """2.15: can the portal reach a carrier's API? Support staff use it
    when a carrier says our status calls aren't arriving."""
    data = request.get_json(silent=True) or {}
    host, port = data.get("host"), data.get("port", 443)
    if not (isinstance(host, str) and HOSTNAME.fullmatch(host)
            and isinstance(port, int) and 0 < port < 65536):
        return jsonify(error="host must be a host name or address,"
                             " port a number"), 400
    try:                                  # no shell: Python connects
        socket.create_connection((host, port), timeout=3).close()
        result = "open"
    except OSError as e:
        result = f"closed ({e.strerror or e})"
    return jsonify(host=host, port=port, result=result)


# --- Partner API (carriers) ------------------------------------------

@app.post("/partner/v1/shipments/<ref>/events")
def partner_event(ref):
    """A carrier reports a status, with an optional note for the
    customer. Notes may contain simple formatting such as <b>."""
    key = request.headers.get("Authorization", "").removeprefix(
        "Bearer ")
    carrier = PARTNER_KEYS.get(key)
    if carrier is None:
        return jsonify(error="Unknown API key"), 401
    data = request.get_json(silent=True) or {}
    status, note = data.get("status"), data.get("note")
    if status not in STATUSES or not isinstance(note, (str, type(None))):
        return jsonify(error="status must be one of: " +
                       ", ".join(STATUSES)), 400
    n = execute_count("UPDATE shipments SET status = %s, note = %s,"
                      " updated_at = UTC_TIMESTAMP() WHERE ref = %s"
                      " AND carrier = %s", (status, note, ref, carrier))
    if n == 0:
        return jsonify(error="Not one of your shipments"), 404
    return jsonify(ok=True, ref=ref, status=status)


# --- tracking (2.15) --------------------------------------------------

@app.post("/api/track")
def track():
    """Public: a consignee enters the reference and their postcode."""
    data = request.get_json(silent=True) or {}
    ref, postcode = data.get("ref"), data.get("postcode")
    if not (isinstance(ref, str) and isinstance(postcode, str)):
        return jsonify(error="ref and postcode must be text"), 400
    doc = docdb().shipments.find_one(
        {"ref": ref, "postcode": postcode},
        {"_id": 0, "ref": 1, "status": 1, "destination": 1,
         "consignee": 1, "delivery": 1, "events": 1})
    if doc is None:
        return jsonify(error="No shipment with that reference and"
                             " postcode"), 404
    return jsonify(shipment=doc)


# --- booking upload (2.15) -------------------------------------------

class BookingFile(ContentHandler):
    """Reads <booking> elements from a CVB-XML booking file."""
    FIELDS = ("ref", "collect", "consignee", "postcode", "pallets")

    def __init__(self):
        super().__init__()
        self.bookings, self.field, self.cur = [], None, None

    def startElement(self, name, attrs):
        if name == "booking":
            self.cur = {}
        elif self.cur is not None and name in self.FIELDS:
            self.field = name
            self.cur[name] = ""

    def characters(self, text):
        if self.field:
            self.cur[self.field] += text

    def endElement(self, name):
        if name == "booking" and self.cur is not None:
            self.bookings.append(self.cur)
            self.cur = None
        self.field = None


@app.post("/api/bookings/upload")
@login_required(("user", "admin"))
def bookings_upload():
    """Step 1 of 2: check a booking file and show what's in it. Step 2
    (confirm) books the collections."""
    handler = BookingFile()
    parser = xml.sax.make_parser()
    # Never load external entities: a booking file can't name files
    # on this server, or addresses it can reach. (False is the
    # default; say so, in case a default changes.)
    parser.setFeature(feature_external_ges, False)
    parser.setContentHandler(handler)
    try:
        parser.parse(io.BytesIO(request.get_data()))
    except xml.sax.SAXParseException as e:
        return jsonify(error=f"Line {e.getLineNumber()}: {e.getMessage()}"
                       ), 400
    return jsonify(bookings=handler.bookings,
                   message=f"{len(handler.bookings)} booking(s) ready to"
                           " confirm")
