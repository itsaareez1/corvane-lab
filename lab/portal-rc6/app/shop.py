"""shop.py: Corvane Supplies, the shop where customers buy prepaid
labels and packaging, at https://portal.corvane.example/shop/.

Built by an agency in six weeks before the 2026 peak season, on the
portal's accounts: a portal session signs you in to the shop too. The
load balancer sends /shop/ here, and /shop/live to shop_ws.py.
Payments go through the payment provider (pay.lab.test in the lab,
in test mode); label layouts go to the Label Service (Java) for a
preview. Lab data, all made up. LAB ONLY.

Release 2.15.0-rc6 (Priya, Thursday 25 March 2027): Wednesday's fixes
for F55 to F58 and F60 to F62. The Label Service's fix for F59 is
Label Service 1.4.1.
"""
import hashlib
import hmac
import html
import json
import os
import ssl
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import pymysql
from flask import (Flask, Response, abort, g, jsonify, redirect,
                   request)

VERSION = "2.15.0-rc6"
SITE = "https://portal.corvane.example"
SESSION_COOKIE = "portal_session"
PAY_API = os.environ.get("PAY_API", "https://pay.lab.test")
PAY_KEY = os.environ.get("PAY_KEY", "")
PAY_WEBHOOK_SECRET = os.environ.get("PAY_WEBHOOK_SECRET", "").encode()
LABELS_URL = os.environ.get("LABELS_URL",
                            "http://labels.corvane.internal:8090")
LAB_CA = "/etc/ssl/certs/corvane-lab-ca.pem"
MAX_LOGO = 2 * 1024 * 1024
MAX_LAYOUT = 256 * 1024

app = Flask(__name__)
app.json.sort_keys = False


# --- database -------------------------------------------------------

def db():
    if "db" not in g:
        g.db = pymysql.connect(
            host=os.environ.get("DB_HOST", "10.10.72.30"),
            user="shop", password=os.environ["DB_PASSWORD"],
            database="shop", autocommit=True,
            cursorclass=pymysql.cursors.DictCursor)
    return g.db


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


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def eur(value):
    return f"{Decimal(value):.2f}"


# --- who's asking ---------------------------------------------------

def current_user():
    """The portal's session, from the portal's own tables."""
    sid = request.cookies.get(SESSION_COOKIE)
    if not sid:
        return None
    return query(
        "SELECT u.id, u.email, u.name, u.role, u.customer_id,"
        " c.name AS company FROM portal.sessions s"
        " JOIN portal.users u ON u.id = s.user_id"
        " JOIN portal.customers c ON c.id = u.customer_id"
        " WHERE s.id = %s AND s.expires_at > UTC_TIMESTAMP()"
        " AND u.active = 1", (sid,), one=True)


def signed_in(fn):
    def inner(*a, **kw):
        g.user = current_user()
        if g.user is None:
            return jsonify(error="Sign in to the portal first"), 401
        return fn(*a, **kw)
    inner.__name__ = fn.__name__
    return inner


# --- pages ----------------------------------------------------------

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{title} | Corvane Supplies</title>
<link rel="stylesheet" href="/shop/static/shop.css">
<link rel="canonical" href="{site}{path}">
</head><body><header><a href="/shop/">Corvane Supplies</a>
<nav><a href="/shop/">Shop</a> <a href="/shop/account">Account</a>
<a href="/">Portal</a></nav></header><main>{body}</main>
<footer>Corvane Logistics AS, Port Halden</footer></body></html>"""

CSS = """body{font:15px system-ui,sans-serif;margin:0;color:#222}
header{background:#123;color:#fff;padding:12px 24px;display:flex;
justify-content:space-between}header a{color:#fff;margin-left:16px}
main{padding:24px;max-width:860px}table{border-collapse:collapse}
td,th{padding:4px 12px;border-bottom:1px solid #ddd;text-align:left}
footer{padding:24px;color:#777}"""


def page(title, body, path):
    return PAGE.format(title=html.escape(title), body=body, site=SITE,
                       path=path)


@app.get("/shop/static/shop.css")
def css():
    return Response(CSS, mimetype="text/css")


@app.get("/shop/")
def home():
    rows = query("SELECT sku, name, unit, list_price_eur FROM products"
                 " ORDER BY sku")
    items = "".join(
        f"<tr><td>{r['sku']}</td><td>{html.escape(r['name'])}</td>"
        f"<td>{html.escape(r['unit'])}</td>"
        f"<td>EUR {eur(r['list_price_eur'])}</td></tr>" for r in rows)
    resp = Response(page(
        "Shop", "<h1>Packaging and prepaid labels</h1><p>List prices."
        " Sign in to the portal to see your company's prices.</p>"
        f"<table>{items}</table>", "/shop/"))
    # The busiest page at peak: let the edge keep it for a minute.
    resp.headers["Cache-Control"] = "public, max-age=60"
    return resp


ACCOUNT_TABS = ("overview", "orders", "vouchers", "addresses")


@app.get("/shop/account")
@app.get("/shop/account/<path:tab>")
def account_page(tab="overview"):
    user = current_user()
    if user is None:
        return redirect("/?next=/shop/account", 302)
    if tab not in ACCOUNT_TABS:
        abort(404)                # never a private page at another path
    cid = user["customer_id"]
    bal = query("SELECT balance_eur FROM balances WHERE customer_id = %s",
                (cid,), one=True)
    vouchers = query("SELECT code, amount_eur FROM vouchers WHERE"
                     " customer_id = %s AND status = 'issued'"
                     " ORDER BY code", (cid,))
    addr = query("SELECT deliver_to FROM addresses WHERE customer_id = %s",
                 (cid,), one=True)
    vrows = "".join(f"<tr><td>{v['code']}</td><td>EUR "
                    f"{eur(v['amount_eur'])}</td></tr>" for v in vouchers)
    body = (f"<h1>{html.escape(user['company'])}</h1>"
            f"<p>Signed in as {html.escape(user['name'])}"
            f" ({html.escape(user['email'])})</p>"
            f"<h2>Credit</h2><p>Balance: EUR "
            f"{eur(bal['balance_eur'] if bal else 0)}</p>"
            f"<h2>Credit vouchers to redeem</h2><table>{vrows}</table>"
            f"<h2>Delivery address</h2><p>"
            f"{html.escape(addr['deliver_to'] if addr else '')}</p>")
    resp = Response(page("Your account", body, "/shop/account"))
    resp.headers["Cache-Control"] = "no-store"
    return resp


# --- the API: catalogue and cart ------------------------------------

@app.get("/shop/api/health")
def health():
    return jsonify(service="Corvane Supplies", status="ok",
                   version=VERSION)


def prices_for(cid):
    return {r["sku"]: r for r in query(
        "SELECT p.sku, p.name, p.unit,"
        " COALESCE(c.price_eur, p.list_price_eur) AS price_eur"
        " FROM products p LEFT JOIN contract_prices c"
        " ON c.sku = p.sku AND c.customer_id = %s ORDER BY p.sku",
        (cid,))}


@app.get("/shop/api/catalog")
@signed_in
def catalog():
    prices = prices_for(g.user["customer_id"])
    resp = jsonify(company=g.user["company"], currency="EUR",
                   products=[{"sku": p["sku"], "name": p["name"],
                              "unit": p["unit"],
                              "price_eur": eur(p["price_eur"])}
                             for p in prices.values()])
    # Prices are per company: no shared cache may keep them.
    resp.headers["Cache-Control"] = "private, no-store"
    resp.headers["Vary"] = "Cookie"
    return resp


def cart_view():
    prices = prices_for(g.user["customer_id"])
    lines, subtotal = [], Decimal("0")
    for row in query("SELECT sku, qty FROM cart_lines WHERE user_id = %s"
                     " ORDER BY sku", (g.user["id"],)):
        p = prices[row["sku"]]
        amount = p["price_eur"] * row["qty"]
        subtotal += amount
        lines.append({"sku": row["sku"], "name": p["name"],
                      "qty": row["qty"], "price_eur": eur(p["price_eur"]),
                      "amount_eur": eur(amount)})
    return lines, subtotal


@app.get("/shop/api/cart")
@signed_in
def cart():
    lines, subtotal = cart_view()
    return jsonify(lines=lines, total_eur=eur(subtotal))


@app.post("/shop/api/cart/lines")
@signed_in
def add_line():
    """Adds QTY of SKU to the cart. The shop's + and - buttons send
    1 and -1; a line that reaches zero is removed, and a line can
    never be below one."""
    body = request.get_json(silent=True) or {}
    sku, qty = body.get("sku"), body.get("qty")
    if sku not in prices_for(g.user["customer_id"]):
        return jsonify(error="No such product"), 404
    if not isinstance(qty, int) or isinstance(qty, bool) or qty == 0 \
            or abs(qty) > 1000:
        return jsonify(error="qty: a whole number from -1000 to 1000,"
                             " not 0"), 422
    line = query("SELECT qty FROM cart_lines WHERE user_id = %s AND"
                 " sku = %s", (g.user["id"], sku), one=True)
    if line is None and qty < 0:
        return jsonify(error="That product isn't in your cart"), 422
    if line is None:
        execute("INSERT INTO cart_lines (user_id, sku, qty) VALUES"
                " (%s, %s, %s)", (g.user["id"], sku, qty))
    elif line["qty"] + qty <= 0:
        execute("DELETE FROM cart_lines WHERE user_id = %s AND sku = %s",
                (g.user["id"], sku))
    else:
        execute("UPDATE cart_lines SET qty = qty + %s WHERE user_id = %s"
                " AND sku = %s", (qty, g.user["id"], sku))
    return cart()


@app.delete("/shop/api/cart")
@signed_in
def empty_cart():
    execute("DELETE FROM cart_lines WHERE user_id = %s", (g.user["id"],))
    return cart()


# --- credit vouchers ------------------------------------------------

@app.get("/shop/api/account")
@signed_in
def account():
    cid = g.user["customer_id"]
    bal = query("SELECT balance_eur FROM balances WHERE customer_id = %s",
                (cid,), one=True)
    return jsonify(company=g.user["company"],
                   balance_eur=eur(bal["balance_eur"] if bal else 0))


def record_credit_note(code, amount):
    """Tells the accounting system about the credit. It takes about a
    second."""
    time.sleep(1)


@app.post("/shop/api/account/vouchers/redeem")
@signed_in
def redeem():
    """Adds a credit voucher (from a credit note) to the company's
    balance. Each voucher can be used once."""
    code = str((request.get_json(silent=True) or {}).get("code", ""))
    cid = g.user["customer_id"]
    v = query("SELECT * FROM vouchers WHERE code = %s AND"
              " customer_id = %s", (code, cid), one=True)
    if v is None:
        return jsonify(error="No such voucher"), 404
    # Check and use in one statement: of any number of requests at
    # once, exactly one changes the row.
    if execute_count("UPDATE vouchers SET status = 'redeemed',"
                     " redeemed_at = %s WHERE code = %s AND"
                     " customer_id = %s AND status = 'issued'",
                     (now(), code, cid)) != 1:
        return jsonify(error="This voucher has already been used"), 409
    record_credit_note(code, v["amount_eur"])
    execute("INSERT INTO balances (customer_id, balance_eur) VALUES"
            " (%s, %s) ON DUPLICATE KEY UPDATE"
            " balance_eur = balance_eur + VALUES(balance_eur)",
            (cid, v["amount_eur"]))
    return jsonify(message=f"Added EUR {eur(v['amount_eur'])} to your"
                           " balance")


# --- checkout and payment -------------------------------------------

def order_json(o):
    lines = query("SELECT sku, qty, price_eur FROM order_lines WHERE"
                  " order_id = %s ORDER BY sku", (o["id"],))
    return {"id": o["id"], "status": o["status"],
            "total_eur": eur(o["total_eur"]), "paid_by": o["paid_by"],
            "lines": [{"sku": x["sku"], "qty": x["qty"],
                       "price_eur": eur(x["price_eur"])} for x in lines],
            "fulfilment": o["fulfilment"]}


def mark_paid(order_id, how):
    o = query("SELECT * FROM orders WHERE id = %s", (order_id,), one=True)
    if o is None or o["status"] != "awaiting_payment":
        return
    labels = query("SELECT SUM(qty) AS n FROM order_lines WHERE"
                   " order_id = %s AND sku LIKE 'LBL-%%'", (order_id,),
                   one=True)["n"] or 0
    note = (f"{labels} pack(s) of prepaid labels issued; "
            if labels > 0 else "") + "to the warehouse at 15:00"
    execute("UPDATE orders SET status = 'paid', paid_by = %s,"
            " paid_at = %s, fulfilment = %s WHERE id = %s",
            (how, now(), note, order_id))


def pay_session(order_id, total):
    data = json.dumps({
        "amount_eur": eur(total), "reference": f"order {order_id}",
        "return_url": f"{SITE}/shop/checkout/return?order={order_id}",
        "webhook_url": "http://10.10.71.30:8080/shop/api/payments/webhook",
    }).encode()
    req = urllib.request.Request(
        f"{PAY_API}/v1/sessions", data=data, method="POST",
        headers={"Authorization": f"Bearer {PAY_KEY}",
                 "Content-Type": "application/json"})
    ctx = ssl.create_default_context(cafile=LAB_CA)
    with urllib.request.urlopen(req, timeout=5, context=ctx) as r:
        return json.load(r)


@app.post("/shop/api/checkout")
@signed_in
def checkout():
    body = request.get_json(silent=True) or {}
    pay_with = body.get("pay_with")
    if pay_with not in ("card", "credit"):
        return jsonify(error="pay_with: card or credit"), 422
    lines, total = cart_view()
    if not lines:
        return jsonify(error="Your cart is empty"), 422
    if any(x["qty"] < 1 for x in lines):
        return jsonify(error="Every line needs a quantity of 1 or"
                             " more"), 422
    if total <= 0:
        return jsonify(error="The total must be more than zero"), 422
    cid = g.user["customer_id"]
    addr = query("SELECT deliver_to FROM addresses WHERE customer_id = %s",
                 (cid,), one=True)
    oid = execute("INSERT INTO orders (customer_id, user_id, status,"
                  " total_eur, deliver_to, created_at) VALUES (%s, %s,"
                  " 'awaiting_payment', %s, %s, %s)",
                  (cid, g.user["id"], total,
                   addr["deliver_to"] if addr else "", now()))
    for x in lines:
        execute("INSERT INTO order_lines (order_id, sku, qty, price_eur)"
                " VALUES (%s, %s, %s, %s)",
                (oid, x["sku"], x["qty"], x["price_eur"]))
    execute("DELETE FROM cart_lines WHERE user_id = %s", (g.user["id"],))
    if pay_with == "credit":
        execute("UPDATE balances SET balance_eur = balance_eur - %s"
                    " WHERE customer_id = %s AND balance_eur >= %s",
                    (total, cid, total))
        if query("SELECT ROW_COUNT() AS n", one=True)["n"] != 1:
            execute("UPDATE orders SET status = 'cancelled' WHERE id = %s",
                    (oid,))
            return jsonify(error="Not enough credit", order=oid), 402
        mark_paid(oid, "credit")
        return jsonify(order=order_json(query(
            "SELECT * FROM orders WHERE id = %s", (oid,), one=True)))
    session = pay_session(oid, total)
    execute("UPDATE orders SET pay_session = %s WHERE id = %s",
            (session["id"], oid))
    return jsonify(order=oid, total_eur=eur(total), pay_url=session["url"])


@app.get("/shop/checkout/return")
@signed_in
def checkout_return():
    """Where the payment page sends the customer back. Only the
    signed webhook marks an order paid; the customer sees the order,
    which says "awaiting_payment" until it arrives."""
    oid = request.args.get("order", type=int)
    o = query("SELECT * FROM orders WHERE id = %s AND customer_id = %s",
              (oid, g.user["customer_id"]), one=True)
    if o is None:
        abort(404)
    return redirect(f"/shop/api/orders/{oid}", 302)


@app.post("/shop/api/payments/webhook")
def payment_webhook():
    """The payment provider calls this, signed with our shared secret,
    when a payment succeeds."""
    raw = request.get_data()
    sig = request.headers.get("X-Pay-Signature", "")
    good = hmac.new(PAY_WEBHOOK_SECRET, raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, good):
        return jsonify(error="Bad signature"), 400
    event = json.loads(raw)
    if event.get("type") == "payment.succeeded":
        o = query("SELECT id FROM orders WHERE pay_session = %s",
                  (event.get("session"),), one=True)
        if o:
            mark_paid(o["id"], "card")
    return jsonify(received=True)


@app.get("/shop/api/orders")
@signed_in
def orders():
    rows = query("SELECT * FROM orders WHERE customer_id = %s ORDER BY id",
                 (g.user["customer_id"],))
    return jsonify(orders=[{"id": o["id"], "status": o["status"],
                            "total_eur": eur(o["total_eur"])}
                           for o in rows])


@app.get("/shop/api/orders/<int:oid>")
@signed_in
def order(oid):
    o = query("SELECT * FROM orders WHERE id = %s AND customer_id = %s",
              (oid, g.user["customer_id"]), one=True)
    if o is None:
        return jsonify(error="No such order"), 404
    return jsonify(order=order_json(o))


# --- logos and label layouts, for printed label rolls ---------------

# What a logo may be, by its first bytes, whatever the browser says.
LOGO_TYPES = {b"\x89PNG\r\n\x1a\n": ("image/png", ".png"),
              b"\xff\xd8\xff": ("image/jpeg", ".jpg")}


@app.post("/shop/api/logos")
@signed_in
def upload_logo():
    f = request.files.get("file")
    if f is None or not f.filename:
        return jsonify(error="Send the logo as the form field file"), 422
    data = f.read(MAX_LOGO + 1)
    if len(data) > MAX_LOGO:
        return jsonify(error="Logos can be 2 MB at most"), 413
    kind = next((t for magic, t in LOGO_TYPES.items()
                 if data.startswith(magic)), None)
    if kind is None:
        return jsonify(error="Logos must be PNG or JPEG files"), 422
    lid = uuid.uuid4().hex[:12]
    name, mimetype = "logo" + kind[1], kind[0]
    execute("INSERT INTO uploads (id, customer_id, filename, content_type,"
            " data, created_at) VALUES (%s, %s, %s, %s, %s, %s)",
            (lid, g.user["customer_id"], name, mimetype, data, now()))
    return jsonify(id=lid, url=f"/shop/uploads/{lid}/{name}"), 201


@app.get("/shop/uploads/<lid>/<name>")
def logo(lid, name):
    """Public, so the label printer's supplier can fetch logos."""
    u = query("SELECT * FROM uploads WHERE id = %s AND filename = %s",
              (lid, name), one=True)
    if u is None:
        abort(404)
    resp = Response(u["data"], content_type=u["content_type"])
    # Even a file saved before this fix can't run as a page here.
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Content-Security-Policy"] = "default-src 'none'; sandbox"
    resp.headers["Content-Disposition"] = "inline"
    return resp


@app.post("/shop/api/labels/preview")
@signed_in
def label_preview():
    """Previews a label layout from the Label Designer (a .cvl file),
    using the Label Service."""
    f = request.files.get("file")
    if f is None or not f.filename.lower().endswith(".cvl"):
        return jsonify(error="Send a .cvl file from the Label Designer"
                             " as the form field file"), 422
    data = f.read(MAX_LAYOUT + 1)
    if len(data) > MAX_LAYOUT:
        return jsonify(error="Layouts can be 256 KB at most"), 413
    req = urllib.request.Request(f"{LABELS_URL}/v1/preview", data=data,
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return Response(r.read(), r.status,
                            mimetype="application/json")
    except urllib.error.HTTPError as e:
        return Response(e.read(), e.code, mimetype="application/json")
