#!/usr/bin/env python3
"""hfcheck.py: is the Halden Freight report complete?

Run it in practice/hf. It looks for eight findings in findings/, for
summary.md and plan.md, and checks what a machine can check. It can't
say whether your report is good. It can say that it isn't finished.
"""
import glob
import hashlib
import os
import re
import subprocess
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvss31  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
NEED = ["title", "severity", "where", "summary", "impact", "steps",
        "evidence", "fix"]
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print("ok " if ok else "FIX", text)


known = {}
for line in open("evidence/MANIFEST.sha256"):
    digest, name = line.split(None, 1)
    known[name.strip()] = digest
secrets = [w.strip() for w in open("never-print.txt")
           if w.strip() and not w.startswith("#")]
files = sorted(glob.glob("findings/HF-0[1-8].yaml"))
say(len(files) == 8, f"eight findings ({len(files)} found)")
used = set()
for path in files:
    f = yaml.safe_load(open(path))
    fid = f.get("id", path)
    missing = [k for k in NEED if not f.get(k)]
    say(not missing, f"{fid}: all parts are there"
        + (f" (missing: {', '.join(missing)})" if missing else ""))
    if f.get("cvss"):
        try:
            real = cvss31.score(f["cvss"])
            say(f.get("score") == real,
                f"{fid}: score matches the vector ({real})")
            say(f.get("severity") == cvss31.band(real)
                or bool(f.get("severity-reason")),
                f"{fid}: rating fits the score, or says why not")
        except ValueError as e:
            say(False, f"{fid}: CVSS vector: {e}")
    else:
        say(bool(f.get("cvss-reason")),
            f"{fid}: no vector, and a reason for that")
    say(len(f.get("steps") or []) >= 2, f"{fid}: two steps or more")
    good = True
    for name in f.get("evidence") or []:
        p = os.path.join("evidence", name)
        used.add(name)
        if name not in known or not os.path.exists(p) or hashlib.sha256(
                open(p, "rb").read()).hexdigest() != known[name]:
            good = False
    say(good and bool(f.get("evidence")),
        f"{fid}: evidence is in the manifest, unchanged")
    owners = all(isinstance(x, dict) and x.get("who") and x.get("when")
                 for x in f.get("fix") or [None])
    say(owners, f"{fid}: every recommendation has a name and a date")
say(used == set(known), "every piece of evidence is used by a finding")
for name in ("summary.md", "plan.md"):
    say(os.path.exists(name), f"{name} exists")
if os.path.exists("summary.md"):
    r = subprocess.run([sys.executable, os.path.join(HERE, "plain.py"),
                        "summary.md"], capture_output=True, text=True)
    say(r.returncode == 0, "summary.md passes plain.py")
if os.path.exists("plan.md"):
    plan = open("plan.md").read()
    left = [f"HF-0{n}" for n in range(1, 9)
            if f"HF-0{n}" not in plan]
    say(not left, "plan.md names every finding"
        + (f" (not: {', '.join(left)})" if left else ""))
text = ""
for path in files + ["summary.md", "plan.md"]:
    if os.path.exists(path):
        text += open(path).read()
say(not any(s in text for s in secrets),
    "no secret from never-print.txt is written out")
print("The report is complete." if not bad
      else f"{bad} things to fix.")
sys.exit(1 if bad else 0)
