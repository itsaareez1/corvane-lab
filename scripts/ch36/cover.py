#!/usr/bin/env python3
"""cover.py PLAN RULES: which steps of the plan would raise an alarm?
ON PAPER ONLY. It holds each step's expected log line against each
rule. Whether the line really appears, only a run can show."""
import re
import sys

import yaml

plan = yaml.safe_load(open(sys.argv[1]))
rules = []
for block in re.split(r"\n\s*\n", open(sys.argv[2]).read()):
    r = dict(re.findall(r"^(\w+): *(.*)$", block, re.M))
    if "match" in r:
        rules.append(r)
hit = 0
for s in [plan["entry"]] + plan["steps"]:
    line = " ".join(s["sample"].split())
    got = [r for r in rules if re.search(r["match"], line)
           and not ("but" in r and re.search(r["but"], line))
           and s.get("lines", 1) >= int(r.get("count", 1))]
    hit += bool(got)
    print(f"{s['id']:<3}{s['technique']:<10}{s['name']:<43}" + (
        " ".join(f"{r['id']} {r['level']}" for r in got) or "-"))
print(f"{hit} of {len(plan['steps']) + 1} steps would raise an alarm, "
      f"with {len(rules)} rules. On paper.")
