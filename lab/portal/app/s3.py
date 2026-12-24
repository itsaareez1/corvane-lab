"""The lab's stand-in for the Amazon S3 bucket corvane-portal-invoices.

It answers path-style GET requests for objects under /srv/objects,
and only with a valid pre-signed link: the signature must match and
the link must not have expired. Errors are XML, as S3's are.
LAB ONLY.
"""
import hmac
import pathlib
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

from flask import Flask, Response, request

import s3sig

ROOT = pathlib.Path("/srv/objects")
app = Flask(__name__)


def error(status, code, message):
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n<Error><Code>'
            f"{code}</Code><Message>{escape(message)}</Message>"
            f"<RequestId>{datetime.now(timezone.utc):%H%M%S%f}</RequestId>"
            "</Error>")
    return Response(body, status, content_type="application/xml")


@app.get("/<bucket>/<path:key>")
def get_object(bucket, key):
    q = request.args
    needed = ["X-Amz-Algorithm", "X-Amz-Credential", "X-Amz-Date",
              "X-Amz-Expires", "X-Amz-SignedHeaders", "X-Amz-Signature"]
    if not all(n in q for n in needed):
        return error(403, "AccessDenied", "Access Denied")
    params = {n: q[n] for n in needed[:-1]}
    expected = s3sig.signature(request.host, request.path, params)
    if not hmac.compare_digest(expected, q["X-Amz-Signature"]):
        return error(403, "SignatureDoesNotMatch",
                     "The request signature we calculated does not "
                     "match the signature you provided.")
    signed = datetime.strptime(q["X-Amz-Date"], "%Y%m%dT%H%M%SZ")
    expires = signed + timedelta(seconds=int(q["X-Amz-Expires"]))
    if datetime.now(timezone.utc).replace(tzinfo=None) > expires:
        return error(403, "AccessDenied", "Request has expired")
    path = (ROOT / bucket / key).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        return error(404, "NoSuchKey",
                     "The specified key does not exist.")
    return Response(path.read_bytes(), content_type="application/pdf")
