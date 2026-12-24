#!/usr/bin/env python3
"""retention.py [--today DATE]: which engagements are due for deletion?

Reads admin/engagement.txt in every folder under ~/engagements and
compares its "delete-after" date with today. It deletes nothing.
"""
import datetime as d
import glob
import os
import sys

today = d.date.today()
if sys.argv[1:2] == ["--today"]:
    today = d.date.fromisoformat(sys.argv[2])
due = 0
for path in sorted(glob.glob(os.path.expanduser(
        "~/engagements/*/admin/engagement.txt"))):
    fact = dict(x.split(":", 1) for x in open(path) if ":" in x)
    fact = {k.strip(): v.strip() for k, v in fact.items()}
    name = path.split("/")[-3]
    try:
        last = d.date.fromisoformat(fact.get("delete-after", ""))
    except ValueError:
        print(f"{name:14} NO DATE   nobody decided when this goes")
        due += 1
        continue
    days = (last - today).days
    if fact.get("hold"):
        print(f"{name:14} ON HOLD   {fact['hold']}")
    elif days < 0:
        print(f"{name:14} OVERDUE   by {-days} days (was {last})")
        due += 1
    else:
        print(f"{name:14} keep      {days} days left (until {last})")
sys.exit(1 if due else 0)
