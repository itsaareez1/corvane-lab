#!/usr/bin/env python3
"""A small intercepting proxy, for the lab's phone only.

  tap.py            show each request that comes through
  tap.py --ca ca    present a certificate from the CA that the app trusts,
                    with another key than the real server's

It answers the phone with its own certificate for app.corvane.example,
reads the request, and passes it on to the real server. Burp and
mitmproxy do the same with more comfort."""
import socket
import ssl
import subprocess
import sys
import threading

K = "keys/"
CERT = "tap"
if sys.argv[1:] == ["--ca", "ca"]:
    CERT = "other"
front = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
front.load_cert_chain(f"{K}{CERT}.pem", f"{K}{CERT}.key")
back = ssl.create_default_context(cafile=f"{K}ca.pem")


def message(f):
    """One HTTP message: (head, body)."""
    head = b""
    while not head.endswith(b"\r\n\r\n"):
        line = f.readline()
        if not line:
            return None, b""
        head += line
    size = [int(x.split(b":")[1]) for x in head.split(b"\r\n")
            if x.lower().startswith(b"content-length:")]
    return head, f.read(size[0]) if size else b""


def serve(c):
    f = c.makefile("rb")
    first = f.readline().decode()
    while f.readline().strip():
        pass
    if not first.startswith("CONNECT app.corvane.example:8443"):
        c.close()                       # nothing else leaves the lab
        return
    c.sendall(b"HTTP/1.1 200 OK\r\n\r\n")
    try:
        phone = front.wrap_socket(c, server_side=True)
        pf = phone.makefile("rb")
        head, body = message(pf)
    except (ssl.SSLError, OSError) as e:
        print("REFUSED  the app hung up:", getattr(e, "reason", e), flush=True)
        return
    if head is None:
        print("REFUSED  the app hung up", flush=True)
        return
    real = back.wrap_socket(socket.create_connection(("127.0.0.1", 8443)),
                            server_hostname="app.corvane.example")
    rf = real.makefile("rb")
    while head:
        lines = head.decode().split("\r\n")
        print("READ    ", lines[0], flush=True)
        for x in lines:
            if x.startswith("Authorization"):
                print("        ", x[:36] + "...", flush=True)
        if body:
            print("        ", body.decode()[:300], flush=True)
        real.sendall(head + body)
        h, b = message(rf)
        phone.sendall(h + b)
        head, body = message(pf)


s = socket.create_server(("127.0.0.1", 8090), reuse_port=False)
while True:
    threading.Thread(target=serve, args=(s.accept()[0],), daemon=True).start()
