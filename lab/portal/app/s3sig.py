"""AWS Signature Version 4 for pre-signed S3 GET links.

The portal uses this to make invoice links, and the lab's S3
stand-in (s3.py) uses it to check them. It follows AWS's published
algorithm for query-string authentication, so the links look and
behave like real ones. LAB ONLY: the keys are AWS's documentation
example keys, published with the book.
"""
import hashlib
import hmac
from datetime import datetime, timezone
from urllib.parse import quote

ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"
SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
REGION = "eu-west-1"
ALGORITHM = "AWS4-HMAC-SHA256"


def _sign(key, msg):
    return hmac.new(key, msg.encode(), hashlib.sha256).digest()


def _signing_key(day):
    k = _sign(("AWS4" + SECRET_KEY).encode(), day)
    k = _sign(k, REGION)
    k = _sign(k, "s3")
    return _sign(k, "aws4_request")


def _canonical_query(params):
    return "&".join(f"{quote(k, safe='-_.~')}={quote(v, safe='-_.~')}"
                    for k, v in sorted(params.items()))


def signature(host, path, params):
    """The signature for a GET of path on host with these params."""
    day = params["X-Amz-Date"][:8]
    canonical = "\n".join(["GET", quote(path, safe="/-_.~"),
                           _canonical_query(params),
                           f"host:{host}\n", "host", "UNSIGNED-PAYLOAD"])
    scope = f"{day}/{REGION}/s3/aws4_request"
    to_sign = "\n".join([ALGORITHM, params["X-Amz-Date"], scope,
                         hashlib.sha256(canonical.encode()).hexdigest()])
    return hmac.new(_signing_key(day), to_sign.encode(),
                    hashlib.sha256).hexdigest()


def presign(host, path, expires, now=None):
    """Return a pre-signed https URL valid for expires seconds."""
    now = now or datetime.now(timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    params = {
        "X-Amz-Algorithm": ALGORITHM,
        "X-Amz-Credential":
            f"{ACCESS_KEY}/{amz_date[:8]}/{REGION}/s3/aws4_request",
        "X-Amz-Date": amz_date,
        "X-Amz-Expires": str(expires),
        "X-Amz-SignedHeaders": "host",
    }
    params["X-Amz-Signature"] = signature(host, path, params)
    return f"https://{host}{quote(path, safe='/-_.~')}?" + \
        _canonical_query(params)
