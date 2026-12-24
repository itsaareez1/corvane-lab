"""lbl-prn01: a networked label printer at Warehouse 1's dispatch desk.
Port 9100 is "raw" printing: whatever arrives is printed. Port 80 is
the status page. LAB ONLY: it prints to a log, not to paper."""
import html
import socketserver
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

state = {"jobs": 0, "last": "(none)"}
lock = threading.Lock()


class Raw(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(3)
        data = b""
        try:
            while len(data) < 65536:
                chunk = self.request.recv(4096)
                if not chunk:
                    break
                data += chunk
        except OSError:
            pass
        if data:
            # A label shows printable characters; anything else comes
            # out as a smudge, shown here as "."
            text = "".join(chr(c) if 32 <= c < 127 else "." for c in data)
            with lock:
                state["jobs"] += 1
                state["last"] = text[:60]
                n = state["jobs"]
            print(f"PRINTED job {n} from {self.client_address[0]}: "
                  f"{len(data)} bytes: {text[:50]}", flush=True)


class Status(BaseHTTPRequestHandler):
    server_version = "LP-2 Embedded Web Server/4.2"
    sys_version = ""

    def do_GET(self):
        with lock:
            jobs, last = state["jobs"], state["last"]
        body = f"""<!DOCTYPE html><html><head>
<title>LP-2 Label Printer - Dispatch W1</title></head><body>
<h1>LP-2 Label Printer</h1>
<p>Location: Warehouse 1, dispatch desk</p>
<p>Status: Ready. Labels printed since power-on: {jobs}</p>
<p>Last job: <code>{html.escape(last)}</code></p>
<p>Firmware 4.2.1</p></body></html>""".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class RawServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    threading.Thread(target=RawServer(("0.0.0.0", 9100), Raw).serve_forever,
                     daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 80), Status).serve_forever()
