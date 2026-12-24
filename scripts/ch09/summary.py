#!/usr/bin/env python3
"""Summarize the JSON file that pytm writes with --json.

  summary.py FILE                  counts by severity
  summary.py FILE "element name"   findings for one element
  summary.py FILE --rule ID        the condition behind a threat
  summary.py FILE --excluded       findings excluded, and why
  summary.py --library REGEX       search pytm's threat library
"""
import json
import os
import re
import sys
from collections import Counter

args = sys.argv[1:]
if args[:1] == ["--library"]:
    import pytm
    path = os.path.join(os.path.dirname(pytm.__file__), "threatlib",
                        "threats.json")
    lib = json.load(open(path))
    hits = [t for t in lib
            if re.search(args[1], t.get("description", "") + " "
                         + t.get("details", ""), re.I)]
    print(len(lib), "threats in the library,", len(hits), "match")
    for t in hits:
        print(f"  {t['SID']:<6}{t['description']}")
    sys.exit()

d = json.load(open(args[0]))
found = d["findings"]
if len(args) == 1:
    print(len(found), "findings,", len(d["excluded_findings"]),
          "excluded,", len({f["threat_id"] for f in found}), "kinds")
    sev = Counter(f["severity"] for f in found)
    for level in ("Very High", "High", "Medium", "Low", "Very Low"):
        print(f"  {level:<10}{sev[level]:>4}")
elif args[1] == "--rule":
    print(next(f["condition"] for f in found
               if f["threat_id"] == args[2]))
elif args[1] == "--excluded":
    for f in d["excluded_findings"]:
        print(f"{f['threat_id']:<6}{f['target']:<23}"
              f"{f['assumption']['name']}")
else:
    for f in found:
        if f["target"] == args[1]:
            print(f"{f['threat_id']:<6}{f['severity']:<10}"
                  f"{f['description']}")
