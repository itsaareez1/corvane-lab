"""Fetch a page over HTTPS with the standard library, checking the
certificate against the lab's own CA."""
import ssl
import urllib.request

ctx = ssl.create_default_context(cafile="corvane-ca.pem")
with urllib.request.urlopen("https://10.10.20.15/", context=ctx,
                            timeout=5) as r:
    print(r.status, r.headers["Server"], r.headers["Content-Type"])
