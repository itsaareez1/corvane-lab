"""banner.py: connect to a TCP port and print what the server says."""
import socket
import sys

host = sys.argv[1]
port = int(sys.argv[2])

try:
    with socket.create_connection((host, port), timeout=3) as s:
        data = s.recv(100)
except OSError as e:
    sys.exit(f"{host}:{port}: {e}")

print(f"{host}:{port} says: {data.decode('ascii', 'replace').strip()}")
