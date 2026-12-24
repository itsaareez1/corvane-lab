"""Abuse-case tests for Corvane Supplies (Chapter 22). Each test is one
of Chapter 21's abuse cases, run against the shop on the test copy
(staging) as a test customer, Ben at Pentest Company B. Standard
library only. Set STAGING_LOGIN to Ben's sign-in JSON, and SHOP to the
site (default https://portal.corvane.example).

AC-01, the voucher race, needs a fresh test voucher for every run, so
it runs where the test data can be made (see the practical lab)."""
import http.cookiejar
import json
import os
import time
import unittest
import urllib.error
import urllib.request
import uuid

SITE = os.environ.get("SHOP", "https://portal.corvane.example")
LOGIN = json.loads(os.environ.get("STAGING_LOGIN") or "{}")


class Client:
    def __init__(self, login=None):
        self.jar = http.cookiejar.CookieJar()
        self.web = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar), NoRedirect)
        if login:
            self.call("POST", "/api/login", login)

    def call(self, method, path, body=None, raw=None, ctype=None):
        data, headers = None, {}
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        if raw is not None:
            data, headers["Content-Type"] = raw, ctype
        req = urllib.request.Request(SITE + path, data, headers,
                                     method=method)
        try:
            r = self.web.open(req, timeout=20)
        except urllib.error.HTTPError as e:
            r = e
        text = r.read().decode(errors="replace")
        r.close()
        try:
            doc = json.loads(text)
        except ValueError:
            doc = None
        return r.status, r.headers, doc, text


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


@unittest.skipUnless(LOGIN, "STAGING_LOGIN is not set")
class AbuseCases(unittest.TestCase):
    def setUp(self):
        self.ben = Client(LOGIN)
        self.ben.call("DELETE", "/shop/api/cart")

    def tearDown(self):
        self.ben.call("DELETE", "/shop/api/cart")

    def test_ac02_only_the_provider_marks_an_order_paid(self):
        self.ben.call("POST", "/shop/api/cart/lines",
                      {"sku": "BOX-M", "qty": 1})
        _, _, doc, _ = self.ben.call("POST", "/shop/api/checkout",
                                     {"pay_with": "card"})
        oid = doc["order"]
        self.ben.call("GET", f"/shop/checkout/return?order={oid}"
                             "&result=success")
        _, _, doc, _ = self.ben.call("GET", f"/shop/api/orders/{oid}")
        self.assertNotEqual(doc["order"]["status"], "paid",
                            f"order {oid} paid without a payment")

    def test_ac03_every_line_is_at_least_one_item(self):
        _, _, doc, _ = self.ben.call("POST", "/shop/api/cart/lines",
                                     {"sku": "WRAP-500", "qty": -1})
        lines = (doc or {}).get("lines", [])
        self.assertFalse(any(x["qty"] < 1 for x in lines),
                         "the cart holds a line below one item")

    def test_ac04_the_server_sets_every_price(self):
        _, _, doc, _ = self.ben.call(
            "POST", "/shop/api/cart/lines",
            {"sku": "BOX-M", "qty": 1, "price_eur": 0.01})
        self.assertEqual(doc["lines"][0]["price_eur"], "16.50")

    def test_ac05_a_logo_can_only_be_a_picture(self):
        svg = (b'<svg xmlns="http://www.w3.org/2000/svg">'
               b'<script>alert(1)</script></svg>')
        b = uuid.uuid4().hex
        body = (f"--{b}\r\nContent-Disposition: form-data; "
                f'name="file"; filename="t.svg"\r\n'
                f"Content-Type: image/svg+xml\r\n\r\n").encode()
        body += svg + f"\r\n--{b}--\r\n".encode()
        status, _, doc, _ = self.ben.call(
            "POST", "/shop/api/logos", raw=body,
            ctype=f"multipart/form-data; boundary={b}")
        if status != 201:
            return                          # refused: that's a pass
        _, headers, _, _ = Client().call("GET", doc["url"])
        csp = headers.get("Content-Security-Policy", "")
        self.assertIn("sandbox", csp, "an uploaded SVG can run script")

    def test_ac07_account_pages_are_never_kept_by_a_shared_cache(self):
        path = f"/shop/account/ac07-{int(time.time())}.css"
        self.ben.call("GET", path)
        _, _, _, text = Client().call("GET", path)
        self.assertFalse("Signed in as" in text,
                         "a cookieless request got Ben's account page")

    def test_ac08_a_company_sees_only_its_own_prices(self):
        _, headers, _, _ = self.ben.call(
            "GET", f"/shop/api/catalog?ac08={int(time.time())}")
        cc = headers.get("Cache-Control", "")
        self.assertTrue("private" in cc or "no-store" in cc,
                        f"catalogue Cache-Control is {cc!r}")


if __name__ == "__main__":
    unittest.main()
