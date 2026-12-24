"""stg-portal01: the customer portal's staging copy, after Priya's
change of 9 February 2027 (findings F6 and F11): debug mode off and
HTTPS only. Still Flask's development server. LAB ONLY."""
import sys
import threading

from flask import Flask, jsonify, redirect, render_template_string

app = Flask(__name__)

LOGIN = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>Corvane Customer Portal (STAGING)</title></head>
<body><p style="background:#ffd54f;padding:6px">STAGING - test data only</p>
<h1>Corvane Customer Portal</h1>
<form method="post" action="/login">
<p><label>Email <input name="email"></label></p>
<p><label>Password <input name="password" type="password"></label></p>
<p><button>Sign in</button> or <a href="/login/sso">sign in with Microsoft</a></p>
</form></body></html>"""


@app.route("/")
def index():
    return redirect("/login")


@app.route("/login")
def login():
    return render_template_string(LOGIN)


@app.route("/api/health")
def health():
    return jsonify(status="ok", env="staging", version="2.14.0-rc3",
                   commit="9f3c1e2", db="stg-portal-db:3306")


def serve(port, tls):
    ctx = ("/etc/stg/tls/stg.crt", "/etc/stg/tls/stg.key") if tls else None
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False,
            ssl_context=ctx)


if __name__ == "__main__":
    serve(443, True)
