#!/usr/bin/env python3
"""due.py [--at DAY] [--list] [--status FILE]: findings and deadlines.

Corvane's Remediation Policy 1.0 gives each rating a number of days
from the day a finding is reported (policy-days.tsv). This script says which findings met their day, which were
late, and which are open past it. Accepted findings have their own
end date and aren't counted as late.
"""
import datetime
import sys

import reg

DAYS = {k: int(v) for k, v in reg.rows("policy-days.tsv")}
args = sys.argv[1:]
at = datetime.date.today()
status = "status.tsv"
if "--at" in args:
    at = reg.day(args[args.index("--at") + 1])
if "--status" in args:
    status = args[args.index("--status") + 1]
findings, _ = reg.load(status)
print(f"as at {at}                 C   H   M   L  all")
groups = {"closed in time": [], "closed late": [],
          "closed, day not recorded": [], "accepted for now": [],
          "open, not yet due": [], "open and overdue": []}
for f in findings:
    days = DAYS.get(f["id"], DAYS[f["severity"]])
    due = f["reported"] + datetime.timedelta(days=days)
    f["due"] = due
    if f["status"] in reg.CLOSED:
        if not f["closed"]:
            g = "closed, day not recorded"
        else:
            g = "closed in time" if f["closed"] <= due else "closed late"
    elif f["status"] == "accepted":
        g = "accepted for now"
    else:
        g = "open and overdue" if at > due else "open, not yet due"
    groups[g].append(f)
for g, fs in groups.items():
    line = [sum(1 for f in fs if f["severity"] == s) for s in reg.SEV]
    print(f"{g:26}" + "".join(f"{n:4}" for n in line) + f"{len(fs):5}")
if "--list" in args:
    late = sorted(groups["open and overdue"],
                  key=lambda f: (reg.SEV.index(f["severity"]), f["due"]))
    print()
    for f in late:
        if f["severity"] not in ("Critical", "High"):
            continue
        print(f"{f['id']:5} {f['severity']:8} due {f['due']}  "
              f"{(at - f['due']).days:3} days  {f['owner']}")
