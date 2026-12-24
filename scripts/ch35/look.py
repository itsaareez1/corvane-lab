#!/usr/bin/env python3
"""Open one of Cora's pages in Firefox, take a picture of it, and show
what arrives at collector.example (that's this machine) meanwhile.
  look.py "/desk?mail=2" desk.png"""
import base64
import http.server
import json
import socket
import subprocess
import sys
import threading
import time


class Collector(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(404)
        self.end_headers()

    def log_request(self, code="-", size="-"):
        print("collector.example got:", self.path, flush=True)


def firefox(what, **args):
    """Firefox's own remote control: length, colon, JSON."""
    m = json.dumps([0, 1, "WebDriver:" + what, args]).encode()
    s.sendall(str(len(m)).encode() + b":" + m)
    return answer()[3]


def answer():
    n = b""
    while not n.endswith(b":"):
        n += s.recv(1)
    out = b""
    while len(out) < int(n[:-1]):
        out += s.recv(65536)
    return json.loads(out)


web = http.server.ThreadingHTTPServer(("", 80), Collector)
threading.Thread(target=web.serve_forever, daemon=True).start()
ff = subprocess.Popen(["firefox-esr", "--headless", "--marionette",
                       "--width", "1000", "--height", "900"],
                      stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL)
for _ in range(40):
    try:
        s = socket.create_connection(("127.0.0.1", 2828))
        break
    except OSError:
        time.sleep(.5)
answer()
firefox("NewSession", capabilities={})
firefox("Navigate", url="http://assist.corvane.example:8080"
        + sys.argv[1])
for _ in range(90):
    if firefox("GetTitle")["value"] == "ready":
        break
    time.sleep(1)
time.sleep(1)
with open(sys.argv[2], "wb") as f:
    f.write(base64.b64decode(firefox("TakeScreenshot", full=True)
                             ["value"]))
ff.terminate()
print("picture:", sys.argv[2])
