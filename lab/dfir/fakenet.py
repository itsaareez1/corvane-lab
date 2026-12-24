#!/usr/bin/env python3
"""fakenet.py ADDRESS FOLDER LOG [CLOCK]: the detonation network's "internet".

A name server that answers every question with ADDRESS, and a web
server on ADDRESS that serves the files in FOLDER, says "ok" to
everything else, and writes each request into LOG. Nothing leaves the
network: whatever a program asks for, it ends up here.

The times in LOG are seconds since this program started, because the
virtual machine's clock shows another date than this container's.
CLOCK is that other date at the moment of the start, in seconds since
1970; the web server's Date header counts on from there.
"""
import http.server
import json
import os
import socket
import socketserver
import struct
import sys
import threading
import time

ADDRESS, FOLDER, LOG = sys.argv[1:4]
CLOCK = float(sys.argv[4]) if len(sys.argv) > 4 else time.time()


START = time.time()


def note(**what):
    what["t"] = round(time.time() - START, 1)
    with open(LOG, "a") as f:
        f.write(json.dumps(what) + "\n")


def name_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("", 53))                         # every address of ours
    while True:
        q, who = s.recvfrom(512)
        if len(q) < 17:
            continue
        end = q.index(b"\0", 12) + 5            # name, type, class
        labels, at = [], 12
        while q[at]:
            labels.append(q[at + 1:at + 1 + q[at]].decode("ascii", "replace"))
            at += q[at] + 1
        qtype = struct.unpack(">H", q[end - 4:end - 2])[0]
        note(kind="dns", client=who[0], name=".".join(labels), type=qtype)
        head = q[:2] + b"\x85\x80" + q[4:6]     # answer, authoritative
        if qtype == 1:                           # A: here I am
            a = b"\xc0\x0c\x00\x01\x00\x01\x00\x00\x00\x3c\x00\x04" \
                + socket.inet_aton(ADDRESS)
            s.sendto(head + b"\0\1\0\0\0\0" + q[12:end] + a, who)
        else:                                    # anything else: nothing
            s.sendto(head + b"\0\0\0\0\0\0" + q[12:end], who)


class Web(http.server.BaseHTTPRequestHandler):
    def version_string(self):
        return "nginx"

    def date_time_string(self, timestamp=None):
        return super().date_time_string(CLOCK + time.time() - START)

    def answer(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        note(kind="http", client=self.client_address[0],
             method=self.command, host=self.headers.get("Host"),
             path=self.path, agent=self.headers.get("User-Agent"),
             bytes=len(body), body=body[:4096].decode("latin-1"))
        f = os.path.join(FOLDER, os.path.basename(self.path.split("?")[0]))
        if self.command == "GET" and os.path.isfile(f):
            data = open(f, "rb").read()
            kind = "application/octet-stream"
        else:
            data, kind = b"ok\n", "text/plain"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_HEAD = do_PUT = answer

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


threading.Thread(target=name_server, daemon=True).start()
Server((ADDRESS, 80), Web).serve_forever()
