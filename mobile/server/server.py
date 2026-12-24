#!/usr/bin/env python3
"""The lab's driver API:  server.py 1|2      1 before, 2 after CHG-0466
Listens on this computer only. All names and addresses are made up."""
import http.server
import json
import os
import random
import ssl
import sys
import urllib.parse

NEW = sys.argv[1:] == ["2"]
HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = os.path.join(HERE, "..", "keys")
PINS = {"D-9001": "4826", "D-9002": "7139"}   # the lab's test drivers
SUPPORT_KEY = "sk-drv-7Qm2vX9cLr4TnB81"
SESSIONS, DONE = {}, set()          # refresh -> [driver, access, device]

R, T = random.Random(30), random.Random(4)   # the same data on every run
FIRST = "Ada Bo Cleo Dag Edda Finn Gro Hedda Ivo Jan Kaia Liv Mads Nils".split()
LAST = "Aker Berg Dahl Eng Foss Holt Lie Moe Nes Rud Sand Vik".split()
STREET = "Kelp Lane,Quay Road,Mill Street,Tern Way,Gannet Close".split(",")
NOTES = ["Ring twice", "Leave with neighbor", "Back door, code {}",
         "Key under the blue pot", "Gate code {}", "Away until Friday, use shed"]
DAYS = [f"2027-03-{d:02}" for d in (1, 4, 9, 12, 17, 22, 25, 30)] + [
    f"2027-04-{d:02}" for d in (2, 7, 9, 13, 16, 20, 23, 27)]


def stops(driver):
    R.seed(driver)
    out = []
    for day in DAYS:
        for _ in range(3):
            out.append(dict(
                ref=f"CVN-{day[2:4]}{day[5:7]}-{R.randrange(10000, 99999)}",
                day=day, name=f"{R.choice(FIRST)} {R.choice(LAST)}",
                address=f"{R.randrange(1, 90)} {R.choice(STREET)}, Port Halden",
                note=R.choice(NOTES).format(R.randrange(1000, 9999)),
                lat=round(58.9 + R.random() / 50, 5),
                lon=round(10.1 + R.random() / 50, 5)))
    return out


ALL = {d: stops(d) for d in PINS}


class Api(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version, sys_version = "driver-api/2.4", ""

    def log_message(self, form, *a):
        print(self.command, self.path.split("&key=")[0], a[1], flush=True)

    def say(self, code, **what):
        b = json.dumps(what).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def go(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        url = urllib.parse.urlsplit(self.path)
        ask = dict(urllib.parse.parse_qsl(url.query))
        path = f"{self.command} {url.path}"
        token = self.headers.get("Authorization", "")[7:]
        if path == "POST /v1/login":
            if PINS.get(body.get("driver")) != body.get("pin"):
                return self.say(401, error="Wrong driver number or PIN")
            return self.start(body["driver"], body.get("device", "phone"))
        if path == "POST /v1/refresh":
            s = SESSIONS.pop(body.get("refresh"), None) if NEW else \
                SESSIONS.get(body.get("refresh"))
            return self.start(s[0], s[2]) if s else \
                self.say(401, error="Please sign in again")
        if path == "GET /v1/support/stops":
            if NEW or ask.get("key") != SUPPORT_KEY:
                return self.say(403, error="Not allowed")
            return self.say(200, stops=ALL.get(ask.get("driver"), []))
        who = next((k for k, s in SESSIONS.items() if s[1] == token), None)
        if not who:
            return self.say(401, error="Please sign in again")
        driver = SESSIONS[who][0]
        mine = ALL[driver]
        if path == "GET /v1/stops":
            return self.say(200, stops=[s for s in mine if not NEW
                                        or s["day"] == DAYS[-1]])
        if path == "POST /v1/logout" and NEW:
            del SESSIONS[who]
            return self.say(200, ok=True)
        ref = url.path.split("/")[3] if url.path.count("/") == 4 else ""
        if path.endswith("/delivered") and ref in [s["ref"] for s in mine]:
            DONE.add(ref)
            if NEW and not body.get("place"):
                return self.say(200, ref=ref, status="delivered",
                                check="no position, sent to dispatch")
            return self.say(200, ref=ref, status="delivered")
        self.say(404, error="Not found")

    do_GET = do_POST = go

    def start(self, driver, device):
        r = "rt_" + T.randbytes(16).hex()
        SESSIONS[r] = [driver, "at_" + T.randbytes(12).hex(), device]
        self.say(200, driver=driver, access=SESSIONS[r][1], refresh=r,
                 days=90)


httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 8443), Api)
tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
tls.load_cert_chain(f"{KEYS}/server.pem", f"{KEYS}/server.key")
httpd.socket = tls.wrap_socket(httpd.socket, server_side=True)
httpd.serve_forever()
