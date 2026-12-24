#!/usr/bin/env python3
"""pci.py [--scope | --list REQ]: the findings in scope for PCI DSS.

For each requirement: findings, and how they stand. Only "retested"
is evidence that a correction was verified; "fixed" is the owner's
word. With --list, the findings under one requirement. With --scope,
how many findings are in scope, connected or out, and the overrides.
"""
import sys

import mapper

args = sys.argv[1:]
findings, _ = mapper.load()
inscope = [f for f in findings if f["scope"] != "out"]
ctl = mapper.controls("pci")
if "--scope" in args:
    for s in ("in", "connected", "out"):
        fs = [f for f in findings if f["scope"] == s]
        op = [f for f in fs if f["status"] not in mapper.CLOSED]
        print(f"{s:10} {len(fs):4} findings, {len(op)} not closed")
    for key, (s, why) in mapper.scope().items():
        if key.startswith("F"):
            print(f"  {key}: {s}. {why}"[:72])
    sys.exit()
if "--list" in args:
    req = args[args.index("--list") + 1]
    for f in inscope:
        if req in f["pci"]:
            print(f"{f['id']:5} {f['severity']:8} {f['status']:8} "
                  f"{mapper.reg.shown(f['title'])[:46]}")
    sys.exit()
print(f"in scope or connected: {len(inscope)} of {len(findings)} "
      "findings")
print(f"{'req.':5}{'all':>4} {'retested':>8} {'fixed':>5} "
      f"{'not closed':>10}  what")
for rid in mapper.order("pci"):
    fs = [f for f in inscope if rid in f["pci"]]
    if not fs:
        continue
    n = {s: sum(1 for f in fs if f["status"] == s)
         for s in ("retested", "fixed")}
    rest = len(fs) - n["retested"] - n["fixed"]
    print(f"{rid:5}{len(fs):4} {n['retested']:8} {n['fixed']:5} "
          f"{rest:10}  {ctl[rid][1][:34]}")
none = [f["id"] for f in inscope if not f["pci"]]
print("in scope, no requirement: " + (" ".join(none) or "none"))
