#!/usr/bin/env python3
"""victim.py: play a signed-in customer opening a link, in a real
browser. It starts Firefox ESR headless with a fresh profile, signs a
test account in through the portal's API, gives the browser that
session cookie, opens the URL and reports what happened: any alert()
dialog, the page title, and the requests your test site recorded.

  ./victim.py URL                      as nobody (no session)
  ./victim.py --as ben URL             as Ben (ben.json)
  ./victim.py --as bea --wait 6 URL
  ./victim.py --third-party-cookies URL   behave like a browser that
                                       sends cookies in cross-site frames
  ./victim.py --shot /tmp/v.png URL    also save a screenshot
  ./victim.py --click 820,232 URL      click once at x,y, halfway
                                       through the wait
  ./victim.py --body URL               print the page's text
  ./victim.py --js "CODE" URL          run CODE in the page once it has
                                       loaded (fill in a form, say) and
                                       print what it returns

Firefox is driven through Marionette, its built-in remote control (the
protocol under WebDriver). LAB ONLY: use it on the lab's sites."""
import argparse
import base64
import json
import os
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.request

PORTAL = "https://portal.corvane.example"
TESTER = "https://tester.lab.test"
LAB_CA = "/usr/local/share/ca-certificates/corvane-lab-ca.crt"
POLICY = "/usr/share/firefox-esr/distribution/policies.json"
HERE = os.path.dirname(os.path.abspath(__file__))
CTX = ssl.create_default_context(cafile=LAB_CA)


def http(url, data=None):
    req = urllib.request.Request(url, data=data and json.dumps(
        data).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, context=CTX, timeout=10) as r:
        return r.headers, r.read().decode()


def sign_in(who):
    """Sign the test account in; return its session cookie value."""
    creds = json.load(open(os.path.join(HERE, f"{who}.json")))
    headers, _ = http(PORTAL + "/api/login", creds)
    cookie = headers["Set-Cookie"].split(";")[0]
    return cookie.split("=", 1)[1]


def trust_lab_ca():
    """Firefox ignores Kali's certificate store: add the lab CA to the
    enterprise policy that Chapter 15's script writes."""
    pol = json.load(open(POLICY)) if os.path.exists(POLICY) else {
        "policies": {}}
    certs = pol["policies"].setdefault("Certificates", {}).setdefault(
        "Install", [])
    if LAB_CA not in certs:
        certs.append(LAB_CA)
        os.makedirs(os.path.dirname(POLICY), exist_ok=True)
        json.dump(pol, open(POLICY, "w"))


class Marionette:
    def __init__(self, port):
        for _ in range(100):
            try:
                self.sock = socket.create_connection(("127.0.0.1", port))
                break
            except OSError:
                time.sleep(0.2)
        else:
            sys.exit("Firefox didn't start")
        self.buf, self.id = b"", 0
        self.read()                      # the server's hello

    def read(self):
        while b":" not in self.buf:
            self.buf += self.sock.recv(65536)
        size, rest = self.buf.split(b":", 1)
        while len(rest) < int(size):
            rest += self.sock.recv(65536)
        self.buf = rest[int(size):]
        return json.loads(rest[:int(size)])

    def cmd(self, name, params=None):
        self.id += 1
        msg = json.dumps([0, self.id, name, params or {}]).encode()
        self.sock.sendall(str(len(msg)).encode() + b":" + msg)
        _, _, error, result = self.read()
        if error:
            raise RuntimeError(error.get("error", error))
        return (result or {}).get("value", result)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--as", dest="who")
    ap.add_argument("--wait", type=float, default=4)
    ap.add_argument("--shot")
    ap.add_argument("--third-party-cookies", action="store_true")
    ap.add_argument("--click")
    ap.add_argument("--body", action="store_true")
    ap.add_argument("--js")
    a = ap.parse_args()

    trust_lab_ca()
    prof = tempfile.mkdtemp(prefix="victim-")
    prefs = {"marionette.port": 2829, "browser.shell.checkDefaultBrowser":
             False, "datareporting.policy.dataSubmissionEnabled": False,
             "app.update.enabled": False, "browser.startup.page": 0}
    if a.third_party_cookies:            # 0 = accept all cookies
        prefs["network.cookie.cookieBehavior"] = 0
    with open(os.path.join(prof, "user.js"), "w") as f:
        for k, v in prefs.items():
            f.write(f"user_pref({json.dumps(k)}, {json.dumps(v)});\n")
    ff = subprocess.Popen(["firefox-esr", "--headless", "--marionette",
                           "--no-remote", "--profile", prof,
                           "--window-size=1280,800"],
                          stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL)
    try:
        m = Marionette(2829)
        m.cmd("WebDriver:NewSession", {"capabilities": {
            "acceptInsecureCerts": False,
            "unhandledPromptBehavior": "ignore"}})
        if a.who:
            m.cmd("WebDriver:Navigate", {"url": PORTAL + "/api/health"})
            m.cmd("WebDriver:AddCookie", {"cookie": {
                "name": "portal_session", "value": sign_in(a.who),
                "path": "/", "secure": True, "httpOnly": True,
                "sameSite": "Lax"}})
            print(f"browser: signed in as {a.who}")
        try:
            http(TESTER + "/reset")
        except Exception:
            pass
        print(f"browser: opening {a.url}")
        try:
            m.cmd("WebDriver:Navigate", {"url": a.url})
        except RuntimeError as e:
            if "alert" not in str(e) and "prompt" not in str(e):
                raise
        if a.js:
            got = m.cmd("WebDriver:ExecuteScript", {"script": a.js,
                                                    "args": []})
            print(f"browser: script returned {got!r}")
        deadline = time.time() + a.wait
        click_at = time.time() + a.wait / 2 if a.click else None
        alerts = []
        while time.time() < deadline:
            if click_at and time.time() > click_at:
                click(m, *map(int, a.click.split(",")))
                print(f"browser: clicked at {a.click}")
                click_at = None
            try:
                text = m.cmd("WebDriver:GetAlertText")
                alerts.append(text)
                if a.shot and len(alerts) == 1:
                    shot(m, a.shot)
                m.cmd("WebDriver:AcceptAlert")
            except RuntimeError:
                time.sleep(0.25)
        for t in dict.fromkeys(alerts):  # each text once, in order
            again = " (more than once)" if alerts.count(t) > 1 else ""
            print(f"browser: alert() said {t!r}{again}")
        if not alerts:
            print("browser: no alert")
            if a.shot:
                shot(m, a.shot)
        print(f"browser: title {title(m)!r}")
        if a.body:
            title(m)
            text = m.cmd("WebDriver:ExecuteScript", {
                "script": "return document.body.innerText", "args": []})
            print("browser: page text", " ".join(text.split())[:300])
        _, got = http(TESTER + "/collected")
        for line in got.splitlines():
            print("tester:", line)
    finally:
        ff.terminate()
        ff.wait()
        shutil.rmtree(prof, ignore_errors=True)


def title(m):
    """The page title; a page that keeps opening alerts gets them
    dismissed first."""
    for _ in range(20):
        try:
            return m.cmd("WebDriver:GetTitle")
        except RuntimeError:
            try:
                m.cmd("WebDriver:AcceptAlert")
            except RuntimeError:
                pass
    return "?"


def click(m, x, y):
    """A real mouse click at x,y: it lands on whatever is on top."""
    m.cmd("WebDriver:PerformActions", {"actions": [{
        "type": "pointer", "id": "mouse",
        "parameters": {"pointerType": "mouse"}, "actions": [
            {"type": "pointerMove", "x": x, "y": y, "duration": 0},
            {"type": "pointerDown", "button": 0},
            {"type": "pointerUp", "button": 0}]}]})
    m.cmd("WebDriver:ReleaseActions")


def shot(m, path):
    png = m.cmd("WebDriver:TakeScreenshot", {"full": False})
    open(path, "wb").write(base64.b64decode(png))


if __name__ == "__main__":
    main()
