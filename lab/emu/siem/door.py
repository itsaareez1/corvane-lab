#!/usr/bin/env python3
"""Lets your browser reach Caldera: 127.0.0.1:8888 -> kali-red:8888."""
import socket
import threading


def pipe(a, b):
    try:
        while data := a.recv(65536):
            b.sendall(data)
    except OSError:
        pass
    for s in (a, b):
        try:
            s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


srv = socket.create_server(("", 8888))
while True:
    c, _ = srv.accept()
    try:
        d = socket.create_connection(("10.10.94.99", 8888), 5)
    except OSError:
        c.close()
        continue
    d.settimeout(None)
    threading.Thread(target=pipe, args=(c, d), daemon=True).start()
    threading.Thread(target=pipe, args=(d, c), daemon=True).start()
