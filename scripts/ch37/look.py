#!/usr/bin/env python3
"""look.py FILE.png [PAGE]: log in to the lab's Wazuh dashboard with
Firefox and take a picture of a page."""
import base64
import configparser
import json
import os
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


def field(name, keys):
    e = firefox("FindElement", using="css selector",
                value=f'[data-test-subj="{name}"]')["value"]
    eid = list(e.values())[0]
    if keys is None:
        firefox("ElementClick", id=eid)
    else:
        firefox("ElementSendKeys", id=eid, text=keys)


here = os.path.dirname(os.path.abspath(__file__))
conf = configparser.ConfigParser(interpolation=None)
conf.read(os.path.join(here, "wz.conf"))
base = "https://wazuh.dashboard:5601"
page = sys.argv[2] if len(sys.argv) > 2 else "/app/threat-hunting"
prof = tempfile.mkdtemp()               # twice as sharp, for print
open(prof + "/user.js", "w").write(
    'user_pref("layout.css.devPixelsPerPx", "2.0");\n')
ff = subprocess.Popen(["firefox-esr", "--headless", "--marionette",
                       "--profile", prof,
                       "--width", "1280", "--height", "860"],
                      stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL)
for _ in range(60):
    try:
        s = socket.create_connection(("127.0.0.1", 2828))
        break
    except OSError:
        time.sleep(.5)
answer()
# Firefox doesn't know the lab's certificate authority. For a picture
# of a lab page that's acceptable; for anything else it isn't.
firefox("NewSession", acceptInsecureCerts=True)
firefox("Navigate", url=base + "/app/login")
time.sleep(6)
field("user-name", conf["indexer"]["user"])
field("password", conf["indexer"]["password"])
field("submit", None)
time.sleep(12)
firefox("Navigate", url=base + page)
time.sleep(int(os.environ.get("WAIT", "20")))
with open(sys.argv[1], "wb") as f:
    f.write(base64.b64decode(firefox("TakeScreenshot", full=False)
                             ["value"]))
ff.terminate()
print("picture:", sys.argv[1])
