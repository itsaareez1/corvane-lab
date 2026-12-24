#!/usr/bin/env python3
"""look.py FILE.png: open the SIEM's alert page in Firefox and take a
picture of it."""
import base64
import json
import socket
import subprocess
import sys
import tempfile
import time


def firefox(what, **args):
    """Firefox's own remote control: length, colon, JSON."""
    m = json.dumps([0, 1, "WebDriver:" + what, args]).encode()
    s.sendall(str(len(m)).encode() + b":" + m)
    return answer()[3]


def answer():
    n = b""
    while not n.endswith(b":"):
        n += s.recv(1)
    out = b""
    while len(out) < int(n[:-1]):
        out += s.recv(65536)
    return json.loads(out)


prof = tempfile.mkdtemp()               # twice as sharp, for print
open(prof + "/user.js", "w").write(
    'user_pref("layout.css.devPixelsPerPx", "2.0");\n')
ff = subprocess.Popen(["firefox-esr", "--headless", "--marionette",
                       "--profile", prof,
                       "--width", "1000", "--height", "420"],
                      stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL)
for _ in range(40):
    try:
        s = socket.create_connection(("127.0.0.1", 2828))
        break
    except OSError:
        time.sleep(.5)
answer()
firefox("NewSession", capabilities={})
firefox("Navigate", url="http://siem01:8000/")
time.sleep(1)
with open(sys.argv[1], "wb") as f:
    f.write(base64.b64decode(firefox("TakeScreenshot", full=True)
                             ["value"]))
ff.terminate()
print("picture:", sys.argv[1])
