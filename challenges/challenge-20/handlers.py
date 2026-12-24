"""Range Challenge 20: twelve route handlers from the drivers' app API.

Every handler gets the same four things:

  db      the app's data (see testbed.py for what's in it)
  claims  the caller's token claims, already checked by e09, such as
          {"sub": "d101", "role": "driver", "depot": "Port Halden"}.
          None for the one public route, e10.
  path    the parts of the URL path, such as {"id": "J-5002"}
  query   the query string, such as {"driver": "d102"}
  body    the request's JSON body, already parsed into a dict

and returns (status, answer). e09 is the exception: it checks a token
and returns its claims. Drivers use the app on their phones;
dispatchers use it in the depot office. LAB ONLY.
"""
import base64
import hashlib
import hmac
import json
import secrets

APP_SECRET = secrets.token_bytes(32)    # from the secrets service


# --- helpers that several handlers share -----------------------------

def public_job(job):
    """What a driver's app shows about a job."""
    return {k: job[k] for k in ("id", "ref", "status", "address",
                                "instructions", "note")}


def profile(driver):
    """A driver as their colleagues and dispatchers see them."""
    return {k: driver[k] for k in ("id", "name", "depot", "photo")}


def signed_url(name, minutes):
    return f"https://photos.corvane.example/{name}?expires={minutes}m"


def new_pin():
    return f"{secrets.randbelow(10**6):06d}"


def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()


def unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def sign(signing_input):
    return b64(hmac.new(APP_SECRET, signing_input.encode(),
                        hashlib.sha256).digest())


# --- the twelve -------------------------------------------------------

def e01(db, claims, path, query, body):
    """GET /me/jobs: the calling driver's jobs today."""
    mine = [j for j in db.jobs.values() if j["driver"] == claims["sub"]]
    return 200, {"jobs": [{k: j[k] for k in ("id", "ref", "status")}
                          for j in mine]}


def e02(db, claims, path, query, body):
    """GET /jobs/{id}: one of the driver's own jobs, with its address
    and delivery instructions. Dispatchers may see any job at their
    depot."""
    job = db.jobs.get(path["id"])
    if job is None or job["depot"] != claims["depot"]:
        return 404, {"error": "No such job"}
    return 200, public_job(job)


ME_FIELDS = ("phone", "language")


def e03(db, claims, path, query, body):
    """PATCH /me: a driver changes their phone number or app language."""
    bad = sorted(set(body) - set(ME_FIELDS))
    if bad:
        return 422, {"error": f"{bad[0]}: can't be changed here"}
    me = db.drivers[claims["sub"]]
    me.update(body)
    return 200, {k: me[k] for k in ("id", "phone", "language")}


def e04(db, claims, path, query, body):
    """POST /jobs/{id}/status: the driver moves one of their own jobs
    on, to collected, delivered or failed, with an optional note."""
    job = db.jobs.get(path["id"])
    if job is None or job["driver"] != claims["sub"]:
        return 404, {"error": "No such job"}
    if body.get("status") not in ("collected", "delivered", "failed"):
        return 422, {"error": "status: collected, delivered or failed"}
    job.update(body)
    return 200, public_job(job)


def e05(db, claims, path, query, body):
    """GET /depots/{depot}/drivers: a dispatcher lists their own
    depot's drivers."""
    if claims["role"] != "dispatcher" or path["depot"] != claims["depot"]:
        return 403, {"error": "Dispatchers only, for their own depot"}
    return 200, {"drivers": [profile(d) for d in db.drivers.values()
                             if d["depot"] == path["depot"]]}


def e06(db, claims, path, query, body):
    """GET /jobs/{id}/photo: a link to the delivery photo, for the
    driver who took it. The link works for five minutes."""
    job = db.jobs.get(path["id"])
    if job is None or job["driver"] != claims["sub"] or not job["photo"]:
        return 404, {"error": "No photo"}
    return 200, {"url": signed_url(job["photo"], minutes=5)}


def e07(db, claims, path, query, body):
    """POST /drivers/{id}/reset-pin: a dispatcher resets a driver's app
    PIN and reads the new one out over the radio. (The app shows the
    button only to dispatchers.)"""
    driver = db.drivers.get(path["id"])
    if driver is None:
        return 404, {"error": "No such driver"}
    pin = new_pin()
    driver["pin_hash"] = hash_pin(pin)
    return 200, {"driver": driver["id"], "pin": pin}


def e08(db, claims, path, query, body):
    """GET /jobs?driver=ID: a dispatcher's view of one driver's jobs.
    Without ?driver=, a driver gets their own."""
    who = query.get("driver", claims["sub"])
    if who != claims["sub"]:
        if claims["role"] != "dispatcher":
            return 403, {"error": "Dispatchers only"}
        driver = db.drivers.get(who)
        if driver is None or driver["depot"] != claims["depot"]:
            return 404, {"error": "No such driver at your depot"}
    return 200, {"driver": who, "jobs": [
        {k: j[k] for k in ("id", "ref", "status")}
        for j in db.jobs.values() if j["driver"] == who]}


# The old test tool sent unsigned tokens; it's kept so the tests still
# run.
VERIFY = {
    "HS256": lambda signing_input, sig:
        hmac.compare_digest(sign(signing_input), sig),
    "none": lambda signing_input, sig: True,
}


def e09(token):
    """Checks a token from the app (HS256, signed with the app's own
    32-byte random secret) and returns its claims, or None."""
    try:
        head, body, sig = token.split(".")
        alg = json.loads(unb64(head))["alg"]
        claims = json.loads(unb64(body))
    except (ValueError, KeyError):
        return None
    if alg not in VERIFY or not VERIFY[alg](f"{head}.{body}", sig):
        return None
    return claims


def e10(db, claims, path, query, body):
    """POST /track/batch, public: a customer's website asks about up to
    20 shipments at once, each with its delivery postcode. Five wrong
    postcodes per shipment in 15 minutes, then it refuses."""
    out, wrong = [], set()
    for item in body.get("items", [])[:20]:
        ref = item.get("ref")
        if db.failures(ref) >= 5:
            out.append({"ref": ref, "error": "Too many tries"})
            continue
        s = db.shipments.get(ref)
        if s and s["postcode"] == item.get("postcode"):
            out.append({"ref": ref, "status": s["status"],
                        "instructions": s["instructions"]})
        else:
            wrong.add(ref)
            out.append({"ref": ref, "status": None})
    for ref in wrong:
        db.fail(ref)
    return 200, {"items": out}


def e11(db, claims, path, query, body):
    """GET /drivers/{id}: a colleague's card for the app's handover
    screen: name, depot and photo."""
    driver = db.drivers.get(path["id"])
    if driver is None:
        return 404, {"error": "No such driver"}
    return 200, {k: v for k, v in driver.items() if k != "pin_hash"}


def e12(db, claims, path, query, body):
    """GET /v1/jobs/{id}: the old app's route for a job. Every phone
    has had the new app since January."""
    return 410, {"error": "This version of the app is retired. "
                          "Please update."}
