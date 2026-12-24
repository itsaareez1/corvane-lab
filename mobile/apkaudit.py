#!/usr/bin/env python3
"""Fourteen questions to an Android app package:  apkaudit.py FILE.apk

It reads and never runs the app. Needs aapt2 and jadx. Each question
names the OWASP MASVS group it belongs to. FAIL means "look here"."""
import glob
import os
import re
import subprocess
import sys

apk = sys.argv[1]
src = ".phone/src/" + os.path.basename(apk)[:-4]


def tool(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


if not os.path.isdir(src):
    tool("jadx", "-q", "-d", src, apk)
manifest = open(src + "/resources/AndroidManifest.xml").read()
code = {os.path.basename(p): open(p).read()
        for p in glob.glob(src + "/sources/**/*.java", recursive=True)
        if not p.endswith("/R.java")}
res = {os.path.basename(p): open(p).read() for p in
       glob.glob(src + "/resources/res/**/*.xml", recursive=True)
       if "/drawable" not in p}


def has(pattern, where=None):
    return [f for f, t in sorted((where or code).items())
            if re.search(pattern, t)]


def attr(name):
    m = re.search(rf'android:{name}="([^"]*)"', manifest)
    return m.group(1) if m else ""


def exported():
    out = []
    for m in re.finditer(r"<(activity|service|receiver|provider)\b(.*?)>"
                         r"(.*?)(?=<activity|<service|<receiver|<provider"
                         r"|</application)", manifest, re.S):
        if 'exported="true"' in m[2] and "category.LAUNCHER" not in m[3]:
            out.append(re.search(r'name="([^"]+)"', m[2])[1].split(".")[-1])
    return out


def pins():
    t = "".join(res.values())
    if "<pin-set" not in t:
        return []
    bad = [] if t.count("<pin digest") > 1 else ["no spare pin"]
    return bad if "expiration=" in t else bad + ["no end date"]


links = [f for f in has(r"loadUrl\(") if "getHost()" not in code[f]
         and "getData()" in code[f]]
checks = [
    ("STORAGE", "Session kept under a keystore key",
     [] if has("AndroidKeyStore") or not has("putString") else
     has("putString")),
    ("STORAGE", "Not copied into backups",
     [] if attr("allowBackup") == "false" else ["allowBackup is on"]),
    ("STORAGE", "Nothing private in the phone's log",
     has(r"Log\.[dvi]\(")),
    ("STORAGE", "No keys or passwords in the package",
     has(r"\b[sp]k-[\w-]{12,}|AKIA|BEGIN .*KEY", {**code, **res})),
    ("CRYPTO", "Modern encryption, no bare hashes",
     has(r'AES/ECB|"AES"\)|"DES|MessageDigest')),
    ("NETWORK", "Certificates are checked",
     has(r"X509TrustManager|setHostnameVerifier")),
    ("NETWORK", "Nothing goes out unencrypted",
     has(r'cleartextTrafficPermitted="true"', res) +
     (["usesCleartextTraffic"] if attr("usesCleartextTraffic") == "true"
      else [])),
    ("NETWORK", "Pins, if any, have a spare and a date", pins()),
    ("PLATFORM", "Only the front door is open to other apps",
     exported()),
    ("PLATFORM", "Links can't choose the page", links),
    ("PLATFORM", "Web pages can't call the app",
     has("addJavascriptInterface")),
    ("PLATFORM", "Screens stay out of pictures",
     [] if has(r"FLAG_SECURE|addFlags\(8192\)") else ["no FLAG_SECURE"]),
    ("CODE", "Built for a current Android",
     [] if int(attr("targetSdkVersion") or 0) >= 34 else
     ["target " + attr("targetSdkVersion")]),
    ("CODE", "Not a debug build",
     ["debuggable"] if attr("debuggable") == "true" else []),
]
for i, (group, what, bad) in enumerate(checks, 1):
    print(f"A{i:02}  {'FAIL' if bad else 'ok  '}  {group:8}  {what}")
    if bad:
        print(" " * 21 + " ", ", ".join(bad))
print(f"\n{sum(bool(c[2]) for c in checks)} of {len(checks)} fail")
