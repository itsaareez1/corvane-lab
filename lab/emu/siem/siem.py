#!/usr/bin/env python3
"""siem01: collects syslog and checks every line against the rules.

A small stand-in for a real SIEM. Chapter 37 brings a real one.
  :514/udp   log lines in
  :8000      GET /                  the alert page, for a browser
             GET /log and /alerts   as JSON lines
             GET /rules             which rule file is loaded
"""
import collections
import html
import http.server
import json
import pathlib
import re
import socket
import threading
import time

LOG, ALERTS = [], []
RULES = pathlib.Path("/etc/siem/rules")
LINE = re.compile(r"<\d+>1 \S+ (\S+) (\S+) \S+ \S+ \S+ ?(.*)", re.S)


def rules():
    """One rule in a paragraph: 'key: value' lines."""
    text = RULES.read_text()
    out = []
    for block in re.split(r"\n\s*\n", text):
        r = dict(re.findall(r"^(\w+): *(.*)$", block, re.M))
        if "match" in r:
            out.append(r)
    return out


seen = collections.defaultdict(list)


def check(e):
    for r in rules():
        text = f"{e['host']} {e['app']}: {e['text']}"
        if not re.search(r["match"], text):
            continue
        if "but" in r and re.search(r["but"], text):
            continue
        n, sec = int(r.get("count", 1)), int(r.get("within", 60))
        key = (r["id"], e["host"])
        seen[key] = [t for t in seen[key] if e["t"] - t < sec] + [e["t"]]
        if len(seen[key]) >= n:
            last = [a for a in ALERTS if (a["rule"], a["host"]) == key]
            seen[key] = []
            if last and e["t"] - last[-1]["t"] < int(r.get("quiet", 20)):
                continue
            ALERTS.append({"t": e["t"], "rule": r["id"], "host": e["host"],
                           "level": r.get("level", "Medium"),
                           "name": r["name"], "text": e["text"]})


def listen():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("", 514))
    while True:
        data = s.recv(8192).decode("utf-8", "replace")
        m = LINE.match(data)
        if not m:
            continue
        e = {"t": time.time(), "host": m[1], "app": m[2],
             "text": m[3].strip("\ufeff \n")}
        LOG.append(e)
        check(e)


def board():
    """The page that the person on duty has open."""
    t0 = LOG[0]["t"] if LOG else 0
    cell = lambda *c: "<tr>" + "".join(
        f"<td>{html.escape(str(x))}</td>" for x in c) + "</tr>"
    rows = "".join(cell(time.strftime("+%M:%S", time.gmtime(a["t"] - t0)),
                        a["level"], a["rule"], a["host"], a["name"],
                        a["text"]) for a in ALERTS)
    return f"""<!doctype html><title>ready</title><style>
body{{font:16px sans-serif;margin:24px;max-width:960px}}
table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #777;padding:6px 10px;text-align:left}}
th{{background:#ddd}} p{{color:#333}}</style>
<h1>siem01: alerts</h1>
<p>Log lines today: {len(LOG)}. Rules loaded: {len(rules())}.
Alerts: {len(ALERTS)}. Sent to: security@corvane.example</p>
<table><tr><th>Time</th><th>Level</th><th>Rule</th><th>Server</th>
<th>What</th><th>Line</th></tr>{rows or cell("-", "-", "-", "-",
"no alerts", "-")}</table>"""


class Web(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        what = {"/log": LOG, "/alerts": ALERTS, "/rules": rules()}
        rows = what.get(self.path)
        body = "".join(json.dumps(r) + "\n" for r in rows or []).encode()
        if self.path == "/":
            rows, body = [], board().encode()
        self.send_response(200 if rows is not None else 404)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_DELETE(self):              # a new day
        LOG.clear(), ALERTS.clear(), seen.clear()
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()


threading.Thread(target=listen, daemon=True).start()
http.server.ThreadingHTTPServer(("", 8000), Web).serve_forever()
