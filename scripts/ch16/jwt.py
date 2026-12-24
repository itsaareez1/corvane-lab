#!/usr/bin/env python3
"""jwt.py: read a JSON Web Token, or make an unsigned copy of one.
    ./jwt.py decode TOKEN          print the header and the claims
    ./jwt.py edit TOKEN k=v ...    print it with claims changed, and
                                   the header and signature kept
    ./jwt.py none TOKEN [k=v ...]  print it with "alg": "none", no
                                   signature, and claims changed
TOKEN can be - for an empty token, to build one from scratch.
A JWT is three Base64url parts joined by dots: header.claims.signature.
LAB ONLY: use "none" only against systems you're authorized to test.
"""
import base64
import json
import sys


def b64d(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def b64e(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def parts(token):
    head, body, sig = token.strip().split(".")
    return json.loads(b64d(head)), json.loads(b64d(body)), sig


cmd, token, changes = sys.argv[1], sys.argv[2], sys.argv[3:]
if token == "-":
    header, claims, sig = {}, {}, ""
else:
    header, claims, sig = parts(token)
for change in changes:          # name=value: JSON if it parses, else text
    name, value = change.split("=", 1)
    try:
        claims[name] = json.loads(value)
    except ValueError:
        claims[name] = value
if cmd == "decode":
    print(json.dumps(header, indent=1))
    print(json.dumps(claims, indent=1))
    print(f"signature: {len(b64d(sig))} bytes")
elif cmd in ("edit", "none"):
    if cmd == "none":
        header, sig = {"alg": "none", "typ": "JWT"}, ""
    print(b64e(json.dumps(header, separators=(",", ":")).encode()) + "." +
          b64e(json.dumps(claims, separators=(",", ":")).encode()) + "." +
          sig)
else:
    sys.exit(__doc__)
