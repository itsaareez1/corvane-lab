#!/usr/bin/env python3
"""count.py BY [--open] [--status FILE]: count the register.

BY is one of: area, status, cause, supplier, month, owner.
--open counts only findings that aren't closed.
"""
import sys

import reg

args = sys.argv[1:]
status = "status.tsv"
if "--status" in args:
    status = args.pop(args.index("--status") + 1)
    args.remove("--status")
only_open = "--open" in args
if only_open:
    args.remove("--open")
by = args[0] if args else "area"
findings, names = reg.load(status)
if only_open:
    findings = [f for f in findings if f["status"] not in reg.CLOSED]


def key(f):
    if by == "cause":
        return names[f["cause"]]
    if by == "supplier":
        return f["supplier"] or "(Corvane's own)"
    if by == "month":
        return f["reported"].strftime("%Y-%m")
    return f[by]


order = []
for f in findings:
    if key(f) not in order:
        order.append(key(f))
if by == "status":
    order = [s for s in reg.STATES if s in order]
if by in ("cause", "supplier"):
    order.sort(key=lambda k: -sum(1 for f in findings if key(f) == k))
width = max(len(k) for k in order + [by])
print(f"{by:{width}}   C   H   M   L  all")
total = [0] * 4
for k in order:
    line = [sum(1 for f in findings
                if key(f) == k and f["severity"] == s) for s in reg.SEV]
    total = [a + b for a, b in zip(total, line)]
    print(f"{k:{width}}" + "".join(f"{n:4}" for n in line)
          + f"{sum(line):5}")
print(f"{'all':{width}}" + "".join(f"{n:4}" for n in total)
      + f"{sum(total):5}")
