"""login.lab.test: the lab's stand-in for Corvane's Microsoft Entra ID
tenant, the identity provider (IdP) Corvane staff sign in with.

It implements just enough OpenID Connect for the portal's staff
sign-in (design note, flow 7): a discovery document, a key set, an
authorization endpoint with a sign-in form, and ID tokens signed
with RS256, returned to the application with response_mode=form_post.
It's not Entra ID and doesn't look like it. LAB ONLY: its signing
key (idp_key.json) is published with the book.
"""
import base64
import hashlib
import html
import json
import secrets
import time

import bcrypt
from flask import Flask, Response, jsonify, request

TENANT = "7f3a2c1e-5b4d-4e8f-9a6b-1c2d3e4f5a6b"
BASE = f"https://login.lab.test/{TENANT}"
ISSUER = f"{BASE}/v2.0"
KEY = json.load(open("idp_key.json"))
JWKS = json.load(open("idp_jwks.json"))
USERS = json.load(open("idp_users.json"))
# Applications registered in the tenant, with their exact redirect
# URIs and the app roles each user has in them.
CLIENTS = {
    "3c9d8e7f-2a1b-4c5d-8e9f-0a1b2c3d4e5f": {
        "name": "Corvane Customer Portal",
        "redirect_uris": ["https://portal.corvane.example/admin/callback"]},
    "b7e14a52-9c3d-4f61-8a2e-5d6c7b8a9f01": {
        "name": "Corvane Timesheets",
        "redirect_uris": ["https://timesheets.corvane.example/signin-oidc"]},
}
SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")

app = Flask(__name__)
app.json.sort_keys = False


def b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def sign_rs256(signing_input):
    """RSASSA-PKCS1-v1_5 with SHA-256, as RFC 7518 defines RS256."""
    n, d = KEY["n"], KEY["d"]
    k = (n.bit_length() + 7) // 8
    t = SHA256_PREFIX + hashlib.sha256(signing_input).digest()
    em = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
    return pow(int.from_bytes(em, "big"), d, n).to_bytes(k, "big")


def id_token(user, client_id, nonce):
    now = int(time.time())
    header = {"alg": "RS256", "kid": KEY["kid"], "typ": "JWT"}
    claims = {
        "aud": client_id, "iss": ISSUER, "iat": now, "nbf": now,
        "exp": now + 3600,
        "name": user["name"], "oid": user["oid"],
        "preferred_username": user["email"],
        "roles": user["roles"].get(client_id, []),
        # A subject identifier that differs for every application.
        "sub": b64url(hashlib.sha256(
            (user["oid"] + client_id).encode()).digest())[:43],
        "tid": TENANT, "nonce": nonce, "ver": "2.0"}
    signing_input = (b64url(json.dumps(header, separators=(",", ":"))
                            .encode()) + "." +
                     b64url(json.dumps(claims, separators=(",", ":"))
                            .encode()))
    return signing_input + "." + b64url(sign_rs256(signing_input.encode()))


def page(title, body, status=200):
    return Response(
        "<!doctype html><html lang=en><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width'>"
        f"<title>{html.escape(title)}</title><style>"
        "body{font:16px system-ui,sans-serif;background:#eef1f4;margin:0}"
        "main{max-width:380px;margin:60px auto;background:#fff;"
        "padding:28px 32px;border:1px solid #c8ced6;border-radius:6px}"
        "h1{font-size:20px;margin:0 0 4px}p.s{color:#555;margin:0 0 18px;"
        "font-size:14px}label{display:block;margin:12px 0 4px;"
        "font-size:14px}input[type=text],input[type=password]"
        "{width:100%;box-sizing:border-box;padding:8px;font-size:15px}"
        "button{margin-top:18px;padding:8px 18px;font-size:15px}"
        ".e{color:#a40000}footer{font-size:12px;color:#666;"
        "margin-top:22px}</style><main>" + body +
        "<footer>login.lab.test: the lab's stand-in for Corvane's "
        "identity provider. LAB ONLY.</footer></main></html>",
        status, content_type="text/html; charset=utf-8")


def error_page(message, status=400):
    return page("Sign-in error", "<h1>Sign-in error</h1>"
                f"<p class=e>{html.escape(message)}</p>", status)


@app.get(f"/{TENANT}/v2.0/.well-known/openid-configuration")
def discovery():
    return jsonify(
        issuer=ISSUER,
        authorization_endpoint=f"{BASE}/oauth2/v2.0/authorize",
        jwks_uri=f"{BASE}/discovery/v2.0/keys",
        response_types_supported=["id_token"],
        response_modes_supported=["form_post"],
        scopes_supported=["openid", "profile", "email"],
        subject_types_supported=["pairwise"],
        id_token_signing_alg_values_supported=["RS256"],
        claims_supported=["aud", "iss", "iat", "nbf", "exp", "name", "oid",
                          "preferred_username", "roles", "sub", "tid",
                          "nonce", "ver"])


@app.get(f"/{TENANT}/discovery/v2.0/keys")
def keys():
    return jsonify(JWKS)


FIELDS = ("client_id", "redirect_uri", "response_type", "response_mode",
          "scope", "state", "nonce")


def check_request(q):
    client = CLIENTS.get(q.get("client_id", ""))
    if client is None:
        return "Unknown application (client_id)."
    if q.get("redirect_uri") not in client["redirect_uris"]:
        return ("The redirect URI in the request doesn't match any "
                "registered for this application.")
    if q.get("response_type") != "id_token" or \
            q.get("response_mode") != "form_post":
        return "Only response_type=id_token with form_post is supported."
    if "openid" not in q.get("scope", "").split():
        return "The scope must include openid."
    if not q.get("nonce"):
        return "A nonce is required."
    return None


def signin_form(q, message=""):
    hidden = "".join(f"<input type=hidden name={f} "
                     f"value='{html.escape(q.get(f, ''), quote=True)}'>"
                     for f in FIELDS)
    app_name = CLIENTS[q["client_id"]]["name"]
    err = f"<p class=e>{html.escape(message)}</p>" if message else ""
    return page("Sign in: Corvane staff (lab)",
                "<h1>Corvane staff sign-in</h1>"
                f"<p class=s>to continue to {html.escape(app_name)}</p>"
                f"{err}<form method=post action='/{TENANT}/login'>"
                f"{hidden}<label for=u>Work email</label>"
                "<input type=text id=u name=username autocomplete=username>"
                "<label for=p>Password</label>"
                "<input type=password id=p name=password "
                "autocomplete=current-password>"
                "<button type=submit>Sign in</button></form>")


@app.get(f"/{TENANT}/oauth2/v2.0/authorize")
def authorize():
    problem = check_request(request.args)
    if problem:
        return error_page(problem)
    return signin_form(request.args)


@app.post(f"/{TENANT}/login")
def login():
    f = request.form
    problem = check_request(f)
    if problem:
        return error_page(problem)
    user = USERS.get(f.get("username", "").strip().lower())
    if user is None or not bcrypt.checkpw(f.get("password", "").encode(),
                                          user["password_hash"].encode()):
        return signin_form(f, "Your email or password is incorrect."), 200
    token = id_token(user, f["client_id"], f["nonce"])
    target = html.escape(f["redirect_uri"], quote=True)
    # form_post: the browser carries the token to the application in an
    # HTML form that submits itself (OpenID Connect Form Post Response
    # Mode).
    return page("Signing you in",
                "<h1>Signing you in...</h1>"
                f"<form method=post action='{target}' id=f>"
                f"<input type=hidden name=id_token value='{token}'>"
                "<input type=hidden name=state value='"
                f"{html.escape(f.get('state', ''), quote=True)}'>"
                "<noscript><button type=submit>Continue</button></noscript>"
                "</form><script>document.getElementById('f').submit()"
                "</script>")


@app.get("/")
def root():
    return error_page("Nothing here. Applications start a sign-in at the "
                      "authorization endpoint.", 404)
