#!/usr/bin/env python3
"""ours.py: whose logins are in the SIEM?
  ours    in the red team's plan: our addresses and accounts
  normal  listed in normal.txt, the logins of an ordinary day
  WHO?    neither. Find out before you go on."""
import collections
import re

from siem import rows

RED = {("mlindqvist", "10.10.94.99"),    # planning day, Marta's login
       ("tidewell", "10.10.94.99"),      # E0, from our own machine
       ("svc-copy", "10.10.94.5")}       # E4 and later, from jump01
KNOWN = {tuple(x.split()[:2]) for x in open("normal.txt")
         if x.strip() and not x.startswith("#")}
n = collections.Counter()
for e in rows("log"):
    m = re.search(r"Accepted (\w+) for (\S+) from (\S+)", e["text"])
    if m:
        who = (m[2], m[3])
        tag = "ours" if who in RED else "normal" if who in KNOWN else "WHO?"
        n[tag, m[2], m[3], e["host"], m[1]] += 1
for (tag, user, src, host, how), k in sorted(n.items()):
    print(f"{tag:<7}{k:>4} x  {user:<10} from {src:<12} to {host:<7} {how}")
