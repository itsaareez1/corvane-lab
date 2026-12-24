#!/usr/bin/env python3
"""matrix.py iso|pci|csf|ssr|fn [--open]: findings by control.

For each control: how many findings touch it, how many of those are
not closed, and the worst rating among the ones not closed. A finding
with three controls is counted in three lines, so the lines don't add
up to 210. With --open, only controls with a finding that isn't closed.
"fn" counts by the CSF's six functions, each finding once per function.
"""
import sys

import mapper

args = sys.argv[1:]
kind = next((a for a in args if not a.startswith("--")), "iso")
findings, _ = mapper.load()
if kind == "fn":
    fn = {r[0]: r[1] for r in mapper.rows("csf2.tsv")}
    print("function   all  not closed  closed")
    for name in dict.fromkeys(fn.values()):
        fs = [f for f in findings
              if any(fn[c] == name for c in f["csf"])]
        op = [f for f in fs if f["status"] not in mapper.CLOSED]
        share = round(100 * (len(fs) - len(op)) / len(fs)) if fs else 0
        print(f"{name:9} {len(fs):4} {len(op):11} {share:6}%")
    sys.exit()
ctl = mapper.controls(kind)
print(f"{'control':8} {'all':>4} {'open':>4}  {'worst open':10}  what")
for cid in mapper.order(kind):
    if kind == "ssr":
        want = set(ctl[cid][2].split())
        fs = [f for f in findings if want & set(f["iso"])]
        label = ctl[cid][1]
    else:
        fs = [f for f in findings if cid in f[kind]]
        label = ctl[cid][-1]
    op = [f for f in fs if f["status"] not in mapper.CLOSED]
    if "--open" in args and not op:
        continue
    print(f"{cid:8} {len(fs):4} {len(op):4}  {mapper.worst(op):10}  "
          f"{label[:40]}")
