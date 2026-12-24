"""Check whether TCP ports are open, with a timeout."""
import socket

def is_open(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

for line in open("hosts.txt"):
    host = line.strip()
    if not host or host.startswith("#"):
        continue
    for port in (22, 53, 443):
        if is_open(host, port):
            print(f"{host}:{port} open")
