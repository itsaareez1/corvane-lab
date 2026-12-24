"""Log in to a switch with telnet and log out: what siem01's 2019
switch check does every minute. Python 3.13 has no telnetlib, so
this speaks just enough of the protocol: it refuses every option
it's offered."""
import os, socket, sys, time

IAC, DONT, DO, WONT, WILL = 255, 254, 253, 252, 251

def read_until(s, marker, timeout=10):
    buf, end = b"", time.time() + timeout
    while marker not in buf and time.time() < end:
        data = s.recv(1024)
        if not data:
            break
        i, out = 0, b""
        while i < len(data):
            if data[i] == IAC and i + 2 < len(data):
                cmd, opt = data[i + 1], data[i + 2]
                if cmd in (DO, DONT):
                    s.send(bytes([IAC, WONT, opt]))
                elif cmd in (WILL, WONT):
                    s.send(bytes([IAC, DONT, opt]))
                i += 3
            else:
                out += data[i:i + 1]
                i += 1
        buf += out
    return buf

host = sys.argv[1]
with socket.create_connection((host, 23), timeout=10) as s:
    read_until(s, b"login: ")
    s.send(b"netadmin\r\n")
    read_until(s, b"Password: ")
    s.send(os.environ["SW_PASSWORD"].encode() + b"\r\n")
    print(read_until(s, b"Logging out.").decode(errors="replace"))
