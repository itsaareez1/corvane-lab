#!/usr/bin/env python3
"""wms01: the warehouse system. Every five seconds it fetches the next
pick list from file01. No list, no parcels.   GET / says how it is."""
import http.server
import socket
import subprocess
import threading
import time

state = {"text": "starting", "wave": 0, "fails": 0}
SSH = ["ssh", "-i", "/run/wms.key", "-o", "StrictHostKeyChecking=accept-new",
       "-o", "ConnectTimeout=3", "-o", "LogLevel=ERROR", "wms@file01"]


def tell(level, text):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.sendto(f"<{level}>1 - wms01 wms - - - {text}".encode(),
             ("10.10.94.10", 514))


def work():
    n = 0
    while True:
        n = n % 40 + 1
        r = subprocess.run(SSH + [f"cat /srv/share/dispatch/picklist-{n:02}"
                                  ".csv"], capture_output=True, text=True)
        if r.returncode == 0:
            if state["fails"] >= 3:
                tell(86, "running again")
            state.update(text=f"RUNNING  {r.stdout.strip()}", fails=0)
        else:
            state["fails"] += 1
            if state["fails"] >= 3:
                state["text"] = f"STOPPED  no pick list {n:02} on file01"
            if state["fails"] == 3:
                tell(82, f"belts stopped: can't read pick list {n:02}")
        time.sleep(5)


class Web(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        body = (state["text"] + "\n").encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


threading.Thread(target=work, daemon=True).start()
http.server.ThreadingHTTPServer(("", 8080), Web).serve_forever()
