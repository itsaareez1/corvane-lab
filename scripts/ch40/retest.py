#!/usr/bin/env python3
"""retest.py [--list]: what the September retest has to look at.

A retest checks claims. So it takes every finding that Corvane
reports as fixed but that nobody outside has checked, every finding
that is partly fixed, and every exception whose date has passed.
Open findings aren't retested: there is nothing to check yet.
"""
import sys

import reg

findings, _ = reg.load()
todo = [f for f in findings if f["status"] in ("fixed", "partly")]
areas = []
for f in todo:
    if f["area"] not in areas:
        areas.append(f["area"])
print(f"{'area':30}   C   H   M   L  all")
for a in areas:
    line = [sum(1 for f in todo if f["area"] == a and f["severity"] == s)
            for s in reg.SEV]
    print(f"{a:30}" + "".join(f"{n:4}" for n in line) + f"{sum(line):5}")
line = [sum(1 for f in todo if f["severity"] == s) for s in reg.SEV]
print(f"{'to retest':30}" + "".join(f"{n:4}" for n in line)
      + f"{sum(line):5}")
seen = sum(1 for f in findings if f["status"] == "retested")
still = sum(1 for f in findings if f["status"] in ("open", "accepted"))
print(f"already retested: {seen}   nothing to check yet: {still}")
if "--list" in sys.argv:
    print()
    for f in todo:
        print(f"{f['id']:5} {f['status']:7} {f['ref'][:22]:22} "
              f"{reg.shown(f['title'])[:34]}")
