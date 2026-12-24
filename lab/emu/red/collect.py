#!/usr/bin/env python3
"""files.collector.example: takes uploads (PUT) and keeps only their name
and size. The content is thrown away: an exercise doesn't collect data."""
import http.server


class Web(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_PUT(self):
        n = int(self.headers.get("Content-Length", 0))
        self.rfile.read(n)
        with open("/tmp/collected.txt", "a") as f:
            f.write(f"{self.path[1:]} {n} bytes from "
                    f"{self.client_address[0]}\n")
        self.send_response(201)
        self.send_header("Content-Length", "0")
        self.end_headers()


http.server.ThreadingHTTPServer(("", 80), Web).serve_forever()
