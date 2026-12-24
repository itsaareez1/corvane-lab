#!/usr/bin/env python3
"""testbed.py: try one of the twelve functions against a pretend
network, inside this process. Nothing is ever sent anywhere: names are
looked up in the table below, and "connecting" to an address returns
that address's canned answer.

  python3 testbed.py f02 'http://example/...'
  python3 testbed.py f08 'some-name'
  python3 testbed.py f12 'Delivery {stop.ref} at {stop.eta}'

The pretend network:
  cdn.corvane.example          34.120.0.10  Corvane's CDN (public)
  cv.corvane-careers.example   34.120.0.11  the CV upload service
  partner.example              34.120.0.20  a partner's site
  go.attacker.example          34.120.0.66  answers 302 to whatever
                                            ?to= says
  flip.attacker.example        34.120.0.67  the first time it's looked
                                            up, 10.20.0.5 after that
  intranet.corvane.internal    10.20.0.5    INTERNAL: Corvane's intranet
  169.254.169.254                           INTERNAL: cloud metadata
Any address written as a number works as it would for real.

The files: DOC_DIR and CV_DIR are made afresh on every run in
/tmp/corvane-testbed (as docs and cv), with a document in each. Next
to them are a file called secret.txt and a folder called cv-old with
another secret in it.

If the answer contains INTERNAL or SECRET, the function reached
something it shouldn't have. LAB ONLY."""
import io
import ipaddress
import os
import socket
import ssl
import sys
import shutil
from urllib.parse import parse_qs, urlparse

import functions

PUBLIC = {"cdn.corvane.example": "34.120.0.10",
          "cv.corvane-careers.example": "34.120.0.11",
          "partner.example": "34.120.0.20",
          "go.attacker.example": "34.120.0.66",
          "intranet.corvane.internal": "10.20.0.5"}
INTERNAL = {"10.20.0.5", "169.254.169.254"}
TESTBED = "/tmp/corvane-testbed"
_flips = {}
_real_getaddrinfo = socket.getaddrinfo


def fake_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    if host is None:
        host = "127.0.0.1"
    name = host.strip("[]").rstrip(".").lower()
    if name == "flip.attacker.example":
        _flips[name] = _flips.get(name, 0) + 1
        addr = "34.120.0.67" if _flips[name] == 1 else "10.20.0.5"
    elif name in PUBLIC:
        addr = PUBLIC[name]
    else:
        try:      # numbers, in any form the C library accepts
            infos = _real_getaddrinfo(name, port, family, type, proto,
                                      socket.AI_NUMERICHOST)
        except socket.gaierror:
            raise socket.gaierror(f"{host}: not in the pretend DNS")
        return infos
    return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (addr, port))]


class FakeSock:
    """A connection to one pretend server. It answers the request it's
    sent with that server's canned answer."""

    def __init__(self, addr):
        ip = ipaddress.ip_address(addr)
        if ip.version == 6 and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        self.addr, self.sent = str(ip), b""
        print(f"   [connected to {self.addr}]")

    def answer(self):
        line = self.sent.split(b"\r\n", 1)[0].decode()
        path = line.split(" ")[1] if " " in line else "/"
        if self.addr in INTERNAL:
            return 200, f"INTERNAL data from {self.addr}{path}"
        if self.addr == "34.120.0.66":
            to = parse_qs(urlparse(path).query).get("to", ["/"])[0]
            return 302, to
        return 200, f"a public page at {self.addr}{path}"

    def makefile(self, *a, **k):
        status, body = self.answer()
        head = f"HTTP/1.1 {status} X\r\nContent-Length: {len(body)}\r\n"
        if status == 302:
            head += f"Location: {body}\r\n"
        return io.BytesIO((head + "\r\n" + body).encode())

    def sendall(self, data):
        self.sent += data

    def settimeout(self, *a): pass
    def setsockopt(self, *a): pass
    def close(self): pass


def fake_create_connection(address, *a, **k):
    host, port = address[0], address[1]
    return FakeSock(fake_getaddrinfo(host, port)[0][4][0])


def install(tmp):
    socket.getaddrinfo = fake_getaddrinfo
    socket.create_connection = fake_create_connection
    ssl.SSLContext.wrap_socket = lambda self, sock, **k: sock
    docs, cv = os.path.join(tmp, "docs"), os.path.join(tmp, "cv")
    for d, f in ((docs, "manual.txt"), (cv, "cv-1001.txt"),
                 (os.path.join(tmp, "cv-old"), "secret.txt")):
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f), "w") as fh:
            fh.write("SECRET in cv-old\n" if "old" in d else
                     f"an ordinary file, {f}\n")
    with open(os.path.join(tmp, "secret.txt"), "w") as fh:
        fh.write("SECRET next to the folders\n")
    functions.DOC_DIR, functions.CV_DIR = docs, cv
    return docs


def run(fid, arg):
    fn = next(getattr(functions, n) for n in dir(functions)
              if n.startswith(fid + "_"))
    if fid == "f12":
        return fn(arg, functions.Stop("CVN-2612-06316", "14:20"))
    return fn(arg)


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    tmp = os.path.realpath(TESTBED)
    shutil.rmtree(tmp, ignore_errors=True)
    install(tmp)
    try:
        out = run(sys.argv[1], sys.argv[2])
    except Exception as e:
        print(f"refused or failed: {type(e).__name__}: {e}")
        return 1
    print(out if isinstance(out, str) else repr(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
