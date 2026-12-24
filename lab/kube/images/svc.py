#!/usr/bin/env python3
"""A tiny stand-in for Corvane's services: says who it is, and nothing
more. LAB ONLY."""
import http.server
import json
import os

NAME, PORT = os.environ.get("NAME", "svc"), int(os.environ.get("PORT", 8080))


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"service": NAME, "uid": os.getuid()}) + "\n"
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *_):
        pass


http.server.ThreadingHTTPServer(("", PORT), H).serve_forever()
