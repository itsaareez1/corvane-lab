#!/usr/bin/env python3
"""rt.py [TESTS.yaml...]: run the rule pack's tests against the engine.
Every test line goes through Wazuh's own logtest, with the rules that
are loaded right now. Exit code 1 if a test fails: a pipeline can use
that to refuse a change (Chapter 22)."""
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

tests = []
for f in sys.argv[1:] or [here + "/pack/tests.yaml"]:
    tests += yaml.safe_load(open(f))
bad = 0
for t in tests:
    line = " ".join((t.get("fires") or t["quiet"]).split())
    if t.get("bare"):               # a device that sends no date
        wz.STAMP, keep = "1 ", wz.STAMP
    out, _ = wz.logtest(line, t.get("times", 1),
                        where="10.10.94.50" if t.get("bare")
                        else "10.10.94.5")
    if t.get("bare"):
        wz.STAMP = keep
    got = str(out.get("rule", {}).get("id", "-"))
    ok = (got == str(t["rule"])) == ("fires" in t)
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {t['name']}"
          + ("" if ok else f"  (rule {got})"))
print(f"{len(tests)} tests, {len(tests) - bad} passed")
sys.exit(1 if bad else 0)
