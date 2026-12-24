#!/usr/bin/env python3
"""Pretend to be the box's old home. ./home.py LIMIT  answers one call."""
import socket
import sys

s = socket.create_server(("127.0.0.1", 8080))
c, _ = s.accept()
print("the box asks:", c.recv(500).decode().strip(),
      flush=True)
c.sendall(b"HTTP/1.0 200 OK\r\n\r\nlimit=%d\n" % int(sys.argv[1]))
