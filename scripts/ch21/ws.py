#!/usr/bin/env python3
"""ws.py: a small WebSocket client for testing. It connects to URL,
sends the cookies from a curl cookie jar (-b) and an Origin header,
sends each MESSAGE as a text frame, and prints every text message it
receives, for --wait seconds after the last one it sent.

  ./ws.py -b bea.jar wss://portal.corvane.example/shop/live \\
      '{"subscribe": 5005}'

Options: -b JAR (cookies), --origin URL (default: the site itself),
--wait SECONDS (default 2). The standard library only. LAB ONLY.
"""
import argparse
import base64
import json
import os
import select
import socket
import ssl
import struct
import sys
import time
from urllib.parse import urlsplit


def cookies_for(jar, host):
    out = []
    for line in open(jar):
        if line.startswith("#HttpOnly_"):
            line = line[len("#HttpOnly_"):]
        elif line.startswith("#") or not line.strip():
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) == 7 and f[0].lstrip(".") in (host, ""):
            out.append(f"{f[5]}={f[6]}")
    return "; ".join(out)


def frame(text):
    data, mask = text.encode(), os.urandom(4)
    head = bytes([0x81])
    head += bytes([0x80 | len(data)]) if len(data) < 126 else \
        bytes([0x80 | 126]) + struct.pack(">H", len(data))
    return head + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(data))


def read_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("closed")
        buf += chunk
    return buf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-b", dest="jar")
    ap.add_argument("--origin")
    ap.add_argument("--wait", type=float, default=2)
    ap.add_argument("url")
    ap.add_argument("messages", nargs="*")
    a = ap.parse_args()
    u = urlsplit(a.url)
    port = u.port or (443 if u.scheme == "wss" else 80)
    sock = socket.create_connection((u.hostname, port), timeout=10)
    if u.scheme == "wss":
        sock = ssl.create_default_context().wrap_socket(
            sock, server_hostname=u.hostname)
    key = base64.b64encode(os.urandom(16)).decode()
    origin = a.origin or f"https://{u.hostname}"
    req = (f"GET {u.path or '/'} HTTP/1.1\r\nHost: {u.hostname}\r\n"
           "Upgrade: websocket\r\nConnection: Upgrade\r\n"
           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
           f"Origin: {origin}\r\n")
    if a.jar:
        req += f"Cookie: {cookies_for(a.jar, u.hostname)}\r\n"
    sock.sendall((req + "\r\n").encode())
    head = b""
    while b"\r\n\r\n" not in head:
        head += sock.recv(1)
    status = head.split(b"\r\n")[0].decode()
    print(status)
    if " 101 " not in status:
        sys.exit(1)
    for m in a.messages:
        sock.sendall(frame(m))
    end = time.time() + a.wait
    while time.time() < end:
        if not select.select([sock], [], [], end - time.time())[0]:
            break
        b1, b2 = read_exact(sock, 2)
        n = b2 & 0x7F
        if n == 126:
            n = struct.unpack(">H", read_exact(sock, 2))[0]
        data = read_exact(sock, n)
        if b1 & 0x0F == 0x1:
            print(data.decode())
        elif b1 & 0x0F == 0x8:
            break
    sock.sendall(bytes([0x88, 0x80]) + os.urandom(4))


if __name__ == "__main__":
    main()
