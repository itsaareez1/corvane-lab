#!/usr/bin/env python3
"""cover.py [TRACES.yaml]: the coverage map. Each expected trace of the
plan goes through the engine, with the rules that are loaded now.
Tested on the bench: the rule fires IF the server writes this line and
the line arrives. Whether it does, only a played step can show."""
import importlib.machinery
import importlib.util
import os
import sys

import yaml

here = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourceFileLoader("wz", here + "/wz")
wz = importlib.util.module_from_spec(importlib.util.spec_from_loader(
    "wz", loader))
loader.exec_module(wz)

steps = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1
                            else here + "/pack/traces.yaml"))
alerted = logged = 0
for s in steps:
    line = " ".join(s["trace"].split()).replace(": ", "[1]: ", 1) \
        if "sshd" in s["trace"] else " ".join(s["trace"].split())
    best, session = None, None
    for _ in range(s.get("lines", 1)):
        out, session = wz.logtest(line, session=session)
        r = out.get("rule")
        if r and (not best or r["level"] > best["level"]):
            best = r
    if best and best["level"] >= 8:
        alerted += 1
        what = f"{best['id']} level {best['level']}"
    elif best and best["level"] >= 3:
        logged += 1
        what = f"{best['id']} level {best['level']} (low)"
    elif out.get("decoder", {}).get("name"):
        logged += 1
        what = "logged"
    else:
        what = "NOT UNDERSTOOD"
    print(f"{s['id']:<3}{s['technique']:<10}{s['name']:<43}{what}")
print(f"{alerted} of {len(steps)} steps raise an alert of level 8 or "
      f"higher, {logged} more are\nlogged. Tested on the bench.")
