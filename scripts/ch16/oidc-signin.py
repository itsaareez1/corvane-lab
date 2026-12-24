#!/usr/bin/env python3
"""oidc-signin.py: sign in to the portal as Corvane staff, the way a
browser does, and show each step of the OpenID Connect flow.
    ./oidc-signin.py support.json
It saves the portal session in staff.jar (curl's cookie format) and
the ID token in id_token.txt. LAB ONLY.
"""
import json
import re
import sys
from http.cookiejar import MozillaCookieJar
from html import unescape

import requests

PORTAL = "https://portal.corvane.example"
creds = json.load(open(sys.argv[1]))
s = requests.Session()
s.cookies = MozillaCookieJar("staff.jar")

# 1. The portal sends the browser to the IdP, with state and nonce.
r = s.get(f"{PORTAL}/admin/login", allow_redirects=False)
print("1. portal:", r.status_code, "->", r.headers["Location"][:44] + "...")
print("   cookie admin_state =", s.cookies._cookies[
    "portal.corvane.example"]["/"]["admin_state"].value)

# 2. The IdP shows its sign-in form; the request's parameters ride
#    along in hidden fields.
r = s.get(r.headers["Location"])
form = dict(re.findall(r"name=(\w+) value='([^']*)'", r.text))
for name in ("client_id", "redirect_uri", "response_type",
             "response_mode", "state", "nonce"):
    print(f"2. idp: {name} = {unescape(form[name])}")

# 3. Sign in. The IdP answers with a form that posts the ID token and
#    the state back to the portal (response_mode=form_post).
form = {k: unescape(v) for k, v in form.items()}
form.update(username=creds["username"], password=creds["password"])
action = re.search(r"action='([^']*)'", r.text).group(1)
r = s.post("https://login.lab.test" + action, data=form)
back = dict(re.findall(r"name=(\w+) value='([^']*)'", r.text))
if "id_token" not in back:
    sys.exit("3. idp: sign-in failed")
target = unescape(re.search(r"action='([^']*)'", r.text).group(1))
print(f"3. idp: id_token of {len(back['id_token'])} characters, "
      f"form_post to\n   {target}")
open("id_token.txt", "w").write(back["id_token"] + "\n")

# 4. The portal checks the state and the token, and starts a session.
r = s.post(target, data=back, allow_redirects=False)
print("4. portal:", r.status_code, r.headers.get("Location", r.text.strip()))
s.cookies.save(ignore_discard=True)
