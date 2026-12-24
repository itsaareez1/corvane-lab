#!/usr/bin/env python3
"""Make a Prowler report short enough to talk about.

  python3 triage.py REPORT.csv             how many, by severity
  python3 triage.py REPORT.csv critical    what they are"""
import csv
import sys
from collections import Counter, defaultdict

rows = [r for r in csv.DictReader(open(sys.argv[1]), delimiter=";")]
bad = [r for r in rows if r["STATUS"] == "FAIL"]
if len(sys.argv) == 2:
    count = Counter(r["SEVERITY"] for r in bad)
    kinds = defaultdict(set)
    for r in bad:
        kinds[r["SEVERITY"]].add(r["CHECK_ID"])
    print(f"{len(rows)} results, {len(bad)} failed")
    for s in ("critical", "high", "medium", "low"):
        print(f"  {s:<9}{count[s]:>4}  from {len(kinds[s])} checks")
else:
    found = defaultdict(list)
    for r in bad:
        if r["SEVERITY"] == sys.argv[2]:
            found[r["CHECK_ID"]].append(r["RESOURCE_UID"].split(":")[-1])
    for check, where in sorted(found.items()):
        print(check)
        for w in sorted(set(where)):
            print("   ", w)
