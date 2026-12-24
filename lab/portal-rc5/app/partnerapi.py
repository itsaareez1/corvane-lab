"""Corvane Partner API 2.3.2, as on the test copy (api.corvane.example),
with Chapter 20's fixes.

Used by customers' ERP systems (v2, OAuth 2.0 client credentials),
their dashboards and carriers' tracking widgets (GraphQL), and two
customers who never moved off v1. Shares the portal's database
(read and write, as the partnerapi user) and its tracking database;
its own tables are in the partnerapi database. LAB ONLY.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import time
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from functools import wraps

import pymongo
import pymysql
from flask import Flask, g, jsonify, request
from graphql import (GraphQLError, build_schema, execute as gql_execute,
                     parse, specified_rules, validate)
from graphql.language import Visitor, visit
from graphql.validation import NoSchemaIntrospectionCustomRule

VERSION = "2.3.2"
ISSUER = "https://api.corvane.example"
JWT_SECRET = os.environ["JWT_SECRET"].encode()
if len(JWT_SECRET) < 32:      # a guessable key signs anyone's token
    raise SystemExit("JWT_SECRET must be at least 32 random bytes")
TOKEN_SECONDS = 3600
TRACK_TRIES, TRACK_WINDOW = 5, timedelta(minutes=15)
TRACK_PER_REQUEST = 5

app = Flask(__name__)
app.json.sort_keys = False
_docdb = None


# --- helpers ------------------------------------------------------------

def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def db():
    if "db" not in g:
        g.db = pymysql.connect(
            host=os.environ.get("DB_HOST", "10.10.72.30"),
            user=os.environ.get("DB_USER", "partnerapi"),
            password=os.environ["DB_PASSWORD"], autocommit=True,
            cursorclass=pymysql.cursors.DictCursor)
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def docdb():
    global _docdb
    if _docdb is None:
        _docdb = pymongo.MongoClient(
            os.environ["DOCDB_URL"],
            serverSelectionTimeoutMS=3000)["tracking"]
    return _docdb


def query(sql, args=(), one=False):
    with db().cursor() as cur:
        cur.execute(sql, args)
        rows = cur.fetchall()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    with db().cursor() as cur:
        cur.execute(sql, args)
        return cur.lastrowid


def plain(row):
    """A database row as JSON-friendly values."""
    out = {}
    for k, v in row.items():
        if isinstance(v, Decimal):
            v = float(v)
        elif isinstance(v, datetime):
            v = v.strftime("%Y-%m-%dT%H:%M:%SZ")
        elif isinstance(v, date):
            v = v.isoformat()
        out[k] = v
    return out


def error(status, code, message):
    return jsonify(error=code, message=message), status


# --- tokens -------------------------------------------------------------
# HS256 only: the header's "alg" is never read, so "none" and key
# confusion don't apply.

def b64u(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def unb64u(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def jwt_encode(claims):
    head = b64u(json.dumps({"alg": "HS256", "typ": "JWT"},
                           separators=(",", ":")).encode())
    body = b64u(json.dumps(claims, separators=(",", ":")).encode())
    sig = hmac.new(JWT_SECRET, f"{head}.{body}".encode(),
                   hashlib.sha256).digest()
    return f"{head}.{body}.{b64u(sig)}"


def jwt_decode(token):
    try:
        head, body, sig = token.split(".")
        good = b64u(hmac.new(JWT_SECRET, f"{head}.{body}".encode(),
                             hashlib.sha256).digest())
        if not hmac.compare_digest(good, sig):
            return None
        claims = json.loads(unb64u(body))
    except (ValueError, TypeError):
        return None
    if (not isinstance(claims, dict) or claims.get("iss") != ISSUER or
            claims.get("exp", 0) < time.time()):
        return None
    return claims


@app.before_request
def authenticate():
    """Bearer tokens (v2 and GraphQL), or a v1 API key."""
    g.auth = None
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        claims = jwt_decode(header[7:].strip())
        if claims:
            g.auth = {"kind": "token", "client": claims.get("sub"),
                      "customer_id": claims.get("cid"),
                      "scopes": str(claims.get("scope", "")).split()}
    elif request.headers.get("X-Api-Key"):
        key = hashlib.sha256(
            request.headers["X-Api-Key"].encode()).hexdigest()
        row = query("SELECT name, customer_id FROM partnerapi.v1_keys"
                    " WHERE key_sha256 = %s", (key,), one=True)
        if row:
            g.auth = {"kind": "v1key", "client": row["name"],
                      "customer_id": row["customer_id"],
                      "scopes": ["shipments:read"]}


def require(scope=None):
    def wrap(view):
        @wraps(view)
        def checked(*args, **kwargs):
            if g.auth is None:
                return error(401, "unauthorized",
                             "A valid access token is required")
            if scope and scope not in g.auth["scopes"]:
                return error(403, "forbidden",
                             f"This needs the {scope} scope")
            return view(*args, **kwargs)
        return checked
    return wrap


# --- index ---------------------------------------------------------------

@app.get("/")
def index():
    return jsonify(service="Corvane Partner API", version=VERSION,
                   docs="/v2/openapi.json")


@app.get("/v2/health")
def health():
    return jsonify(status="ok", version=VERSION)


@app.get("/v2/openapi.json")
def openapi():
    with open(os.path.join(os.path.dirname(__file__),
                           "openapi-v2.json")) as f:
        return app.response_class(f.read(), mimetype="application/json")


@app.post("/v2/oauth/token")
def token():
    """OAuth 2.0 client credentials (RFC 6749, section 4.4)."""
    auth = request.authorization
    if request.form.get("grant_type") != "client_credentials":
        return jsonify(error="unsupported_grant_type"), 400
    if auth is None or not auth.username or auth.password is None:
        return jsonify(error="invalid_client"), 401
    row = query("SELECT client_id, customer_id, scopes, secret_sha256"
                " FROM partnerapi.clients WHERE client_id = %s",
                (auth.username,), one=True)
    given = hashlib.sha256(auth.password.encode()).hexdigest()
    if row is None or not hmac.compare_digest(row["secret_sha256"], given):
        return jsonify(error="invalid_client"), 401
    execute("UPDATE partnerapi.clients SET last_used_at = %s,"
            " last_ip = %s WHERE client_id = %s",
            (now(), request.remote_addr, row["client_id"]))
    issued = int(time.time())
    claims = {"iss": ISSUER, "sub": row["client_id"],
              "cid": row["customer_id"], "scope": row["scopes"],
              "iat": issued, "exp": issued + TOKEN_SECONDS}
    return jsonify(access_token=jwt_encode(claims), token_type="Bearer",
                   expires_in=TOKEN_SECONDS, scope=row["scopes"])


@app.get("/v2/me")
@require()
def me():
    return jsonify(client=g.auth["client"],
                   customer_id=g.auth["customer_id"],
                   scopes=g.auth["scopes"])


# --- v2: shipments --------------------------------------------------------

SHIPMENT_FIELDS = ("ref, origin, destination, carrier, status, note,"
                   " updated_at")


def own_customer():
    cid = g.auth["customer_id"]
    return cid if isinstance(cid, int) else None


@app.get("/v2/shipments")
@require("shipments:read")
def shipments():
    cid = own_customer()
    if cid is None:
        return error(403, "forbidden", "This client has no customer")
    rows = query("SELECT ref, origin, destination, carrier, status,"
                 " updated_at FROM portal.shipments WHERE customer_id = %s"
                 " ORDER BY ref", (cid,))
    return jsonify(customer_id=cid, count=len(rows),
                   shipments=[plain(r) for r in rows])


@app.get("/v2/shipments/<ref>")
@require("shipments:read")
def shipment(ref):
    # A customer's view: the fields the documentation promises, and
    # nothing from Corvane's own tables. (The finance dashboard gets
    # its costs from its own route.)
    row = query("SELECT " + SHIPMENT_FIELDS + " FROM portal.shipments"
                " WHERE ref = %s AND customer_id = %s",
                (ref, own_customer()), one=True)
    if row is None:
        return error(404, "not_found", "No such shipment")
    return jsonify(plain(row))


# --- v2: bookings ---------------------------------------------------------

PLACES = ("Aarhus", "Budapest", "Gothenburg", "Hamburg", "Leeds",
          "Manchester", "Oslo", "Port Halden DC1", "Port Halden DC2",
          "Rotterdam")


def check_collect(v):
    try:
        day = date.fromisoformat(v)
    except (TypeError, ValueError):
        return "a date, YYYY-MM-DD"
    if day < now().date():
        return "must not be in the past"


def check_place(v):
    if v not in PLACES:
        return "one of " + ", ".join(PLACES)


def check_pallets(v):
    if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 33:
        return "a whole number from 1 to 33"


BOOKING_FIELDS = {"collect": check_collect, "origin": check_place,
                  "destination": check_place, "pallets": check_pallets}
BOOKING_COLUMNS = ("customer_id", "collect", "origin", "destination",
                   "pallets", "price_eur", "status")
BOOKING_CHANGES = ("collect", "pallets")    # all a PATCH may change


def validate_booking(body, partial=False):
    """Error messages for a booking, or an empty list."""
    errors = []
    for field, check in BOOKING_FIELDS.items():
        if field in body:
            problem = check(body[field])
            if problem:
                errors.append(f"{field}: {problem}")
        elif not partial:
            errors.append(f"{field}: required")
    allowed = BOOKING_CHANGES if partial else BOOKING_FIELDS
    for field in sorted(set(body) - set(allowed)):
        errors.append(f"{field}: can't be set" if field in BOOKING_FIELDS
                      or field in BOOKING_COLUMNS else
                      f"{field}: unknown field")
    return errors


def price(origin, destination, pallets):
    """The rate card's quote: a base, per pallet, and between cities."""
    base = 95 if origin.split()[0] == destination.split()[0] else 260
    return Decimal(base) + Decimal("41.50") * pallets


def booking_row(bid):
    return query("SELECT id, customer_id, collect, origin, destination,"
                 " pallets, price_eur, status, created_at"
                 " FROM partnerapi.bookings WHERE id = %s AND"
                 " customer_id = %s", (bid, own_customer()), one=True)


@app.get("/v2/bookings")
@require("bookings:write")
def bookings():
    rows = query("SELECT id, collect, origin, destination, pallets,"
                 " price_eur, status FROM partnerapi.bookings"
                 " WHERE customer_id = %s ORDER BY id", (own_customer(),))
    return jsonify(bookings=[plain(r) for r in rows])


@app.post("/v2/bookings")
@require("bookings:write")
def new_booking():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error(400, "bad_request", "Send a JSON object")
    problems = validate_booking(body)
    if problems:
        return jsonify(error="invalid", problems=problems), 422
    if own_customer() is None:
        return error(403, "forbidden", "This client has no customer")
    bid = execute(
        "INSERT INTO partnerapi.bookings (customer_id, collect, origin,"
        " destination, pallets, price_eur, status, created_by,"
        " created_at) VALUES (%s, %s, %s, %s, %s, %s, 'quoted', %s, %s)",
        (own_customer(), body["collect"], body["origin"],
         body["destination"], body["pallets"],
         price(body["origin"], body["destination"], body["pallets"]),
         g.auth["client"], now()))
    return jsonify(plain(booking_row(bid))), 201


@app.get("/v2/bookings/<int:bid>")
@require("bookings:write")
def get_booking(bid):
    row = booking_row(bid)
    if row is None:
        return error(404, "not_found", "No such booking")
    return jsonify(plain(row))


@app.patch("/v2/bookings/<int:bid>")
@require("bookings:write")
def change_booking(bid):
    """Change the collection date or the number of pallets."""
    row = booking_row(bid)
    if row is None:
        return error(404, "not_found", "No such booking")
    if row["status"] != "quoted":
        return error(409, "conflict", "Only a quoted booking can change")
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error(400, "bad_request", "Send a JSON object")
    problems = validate_booking(body, partial=True)
    if problems:
        return jsonify(error="invalid", problems=problems), 422
    changes = {k: body[k] for k in BOOKING_CHANGES if k in body}
    if "pallets" in changes:    # the price is always the server's
        changes["price_eur"] = price(row["origin"], row["destination"],
                                     changes["pallets"])
    if changes:
        execute("UPDATE partnerapi.bookings SET " +
                ", ".join(f"{k} = %s" for k in changes) +
                " WHERE id = %s", (*changes.values(), bid))
    return jsonify(plain(booking_row(bid)))


@app.post("/v2/bookings/<int:bid>/confirm")
@require("bookings:write")
def confirm_booking(bid):
    """The customer accepts the quoted price."""
    row = booking_row(bid)
    if row is None:
        return error(404, "not_found", "No such booking")
    if row["status"] != "quoted":
        return error(409, "conflict", f"The booking is {row['status']}")
    execute("UPDATE partnerapi.bookings SET status = 'confirmed'"
            " WHERE id = %s", (bid,))
    return jsonify(plain(booking_row(bid)))


@app.delete("/v2/bookings/<int:bid>")
@require("bookings:write")
def cancel_booking(bid):
    row = booking_row(bid)
    if row is None:
        return error(404, "not_found", "No such booking")
    execute("UPDATE partnerapi.bookings SET status = 'cancelled'"
            " WHERE id = %s", (bid,))
    return jsonify(plain(booking_row(bid)))


# --- v2: administration ---------------------------------------------------

@app.get("/v2/admin/clients")
@require("admin")
def admin_clients():
    rows = query("SELECT client_id, name, customer_id, scopes,"
                 " created_at, last_used_at, last_ip"
                 " FROM partnerapi.clients ORDER BY client_id")
    return jsonify(clients=[plain(r) for r in rows])


# --- v1 (deprecated) --------------------------------------------------------

@app.get("/v1/")
def v1_index():
    return jsonify(version="1", deprecated=True,
                   endpoints=["/v1/customers/{customer_id}/shipments",
                              "/v1/customers/{customer_id}/shipments/{ref}"])


def v1_customer_ok(cid):
    # v1 is for the two customers' v1 keys only, each for its own
    # customer number. A v2 token is refused here, not trusted.
    return g.auth["kind"] == "v1key" and g.auth["customer_id"] == cid


@app.get("/v1/customers/<int:cid>/shipments")
@require("shipments:read")
def v1_shipments(cid):
    if not v1_customer_ok(cid):
        return error(403, "forbidden", "Not your customer number")
    rows = query("SELECT ref, origin, destination, status, updated_at"
                 " FROM portal.shipments WHERE customer_id = %s"
                 " ORDER BY ref", (cid,))
    return jsonify(customer=cid, shipments=[plain(r) for r in rows])


@app.get("/v1/customers/<int:cid>/shipments/<ref>")
@require("shipments:read")
def v1_shipment(cid, ref):
    if not v1_customer_ok(cid):
        return error(403, "forbidden", "Not your customer number")
    row = query("SELECT ref, origin, destination, carrier, status, note,"
                " updated_at FROM portal.shipments WHERE customer_id = %s"
                " AND ref = %s", (cid, ref), one=True)
    if row is None:
        return error(404, "not_found", "No such shipment")
    return jsonify(plain(row))


# --- GraphQL ----------------------------------------------------------------

SCHEMA = build_schema('''
"Customers' dashboards and carriers' tracking widgets."
type Query {
  "The client the token belongs to."
  me: Client
  "Your shipments. Needs a token with shipments:read."
  shipments(first: Int = 20): [Shipment!]!
  shipment(ref: String!): Shipment
  """
  Public, for tracking widgets: no token. Five wrong tries per
  reference in 15 minutes, as on the portal's tracking page.
  """
  track(ref: String!, postcode: String!): Tracking
}

type Client {
  clientId: String!
  customerId: Int
  scopes: [String!]!
}

type Shipment {
  ref: String!
  origin: String!
  destination: String!
  carrier: String!
  status: String!
  note: String
  updatedAt: String!
}

type Tracking {
  ref: String!
  status: String!
  destination: String!
  consignee: String
  delivery: String
  events: [Event!]!
}

type Event {
  at: String!
  place: String!
  text: String!
}
''')

CAMEL = {"updated_at": "updatedAt"}


def gql_shipment(row):
    return {CAMEL.get(k, k): v for k, v in plain(row).items()}


def need_token(scope):
    if g.auth is None or scope not in g.auth["scopes"]:
        raise GraphQLError(f"This needs a token with {scope}")


def resolve_me(_root, _info):
    if g.auth is None:
        return None
    return {"clientId": g.auth["client"],
            "customerId": g.auth["customer_id"],
            "scopes": g.auth["scopes"]}


def resolve_shipments(_root, _info, first=20):
    need_token("shipments:read")
    rows = query("SELECT " + SHIPMENT_FIELDS + " FROM portal.shipments"
                 " WHERE customer_id = %s ORDER BY ref LIMIT %s",
                 (own_customer(), max(0, min(first, 100))))
    return [gql_shipment(r) for r in rows]


def resolve_shipment(_root, _info, ref):
    need_token("shipments:read")
    row = query("SELECT " + SHIPMENT_FIELDS + " FROM portal.shipments"
                " WHERE ref = %s AND customer_id = %s",
                (ref, own_customer()), one=True)
    return gql_shipment(row) if row else None


def resolve_track(_root, info, ref, postcode):
    fails = docdb().track_failures
    if fails.count_documents({"ref": ref, "at": {
            "$gt": now() - TRACK_WINDOW}}) >= TRACK_TRIES:
        raise GraphQLError("Too many tries. Please wait a few minutes.")
    doc = docdb().shipments.find_one(
        {"ref": ref, "postcode": postcode},
        {"_id": 0, "ref": 1, "status": 1, "destination": 1,
         "consignee": 1, "delivery": 1, "events": 1})
    if doc is None:       # every wrong guess counts, at once
        fails.insert_one({"ref": ref, "at": now()})
    return doc


for _name, _fn in (("me", resolve_me), ("shipments", resolve_shipments),
                   ("shipment", resolve_shipment),
                   ("track", resolve_track)):
    SCHEMA.query_type.fields[_name].resolve = _fn


class FieldCounter(Visitor):
    """Counts how often a field is asked for, aliases and all."""
    def __init__(self, name):
        super().__init__()
        self.name, self.count = name, 0

    def enter_field(self, node, *_):
        if node.name.value == self.name:
            self.count += 1


def count_fields(document, name):
    counter = FieldCounter(name)
    visit(document, counter)
    return counter.count


@app.post("/graphql")
def graphql_endpoint():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get("query"),
                                                    str):
        return error(400, "bad_request",
                     'Send {"query": "...", "variables": {...}}')
    try:
        document = parse(body["query"])
    except GraphQLError as e:
        return jsonify(errors=[{"message": e.message}], data=None)
    # No introspection: the schema is documented for customers, and
    # needn't be handed to everyone else.
    problems = validate(SCHEMA, document, (*specified_rules,
                                           NoSchemaIntrospectionCustomRule))
    if not problems and count_fields(document, "track") > TRACK_PER_REQUEST:
        problems = [GraphQLError(f"At most {TRACK_PER_REQUEST} tracking"
                                 " lookups per request")]
    if problems:
        return jsonify(errors=[{"message": e.message} for e in problems],
                       data=None)
    result = gql_execute(SCHEMA, document,
                         variable_values=body.get("variables"),
                         operation_name=body.get("operationName"))
    out = {}
    if result.errors:
        out["errors"] = [{"message": e.message, "path": e.path}
                         for e in result.errors]
    out["data"] = result.data
    return jsonify(out)
