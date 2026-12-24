#!/usr/bin/env python3
"""jwt.py: read and make HS256 JSON Web Tokens, for the lab.

  ./jwt.py show TOKEN            print the header and the claims
  ./jwt.py sign SECRET CLAIMS    make a token; CLAIMS is a JSON object

"exp" and "iat" are set to now and an hour from now if CLAIMS leaves
them out. LAB ONLY: sign only what your rules of engagement allow.
"""
import base64
import hashlib
import hmac
import json
import sys
import time


def b64u(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def unb64u(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def show(token):
    head, body, _sig = token.split(".")
    print(json.dumps(json.loads(unb64u(head))))
    print(json.dumps(json.loads(unb64u(body)), indent=2))


def sign(secret, claims):
    claims = json.loads(claims)
    claims.setdefault("iat", int(time.time()))
    claims.setdefault("exp", claims["iat"] + 3600)
    head = b64u(json.dumps({"alg": "HS256", "typ": "JWT"},
                           separators=(",", ":")).encode())
    body = b64u(json.dumps(claims, separators=(",", ":")).encode())
    sig = hmac.new(secret.encode(), f"{head}.{body}".encode(),
                   hashlib.sha256).digest()
    print(f"{head}.{body}.{b64u(sig)}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "show":
        show(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "sign":
        sign(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
