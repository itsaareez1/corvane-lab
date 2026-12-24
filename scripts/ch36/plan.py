#!/usr/bin/env python3
"""plan.py PLAN: read an emulation plan and check it against ATT&CK.
For each step: does the technique exist, and where does the behavior
come from?   group     ATT&CK says that the group does this
             via NAME  a program that the group uses does this
             advisory  from the advisory named in the plan
             ours      our own stand-in. Say so in the report."""
import sys

import yaml

from attack import Attack, number

plan = yaml.safe_load(open(sys.argv[1]))
a = Attack()
g = a.group(plan["group"])
mine = {number(t) for t in a.used_by(g)}
tools = {}
for prog in a.used_by(g, "tool") + a.used_by(g, "malware"):
    for t in a.used_by(prog):
        tools.setdefault(number(t), prog["name"])
print(f"{plan['name']}: {plan['question']}")
print(f"behavior borrowed from {g['name']} ({number(g)}), "
      f"ATT&CK {a.version}" + (f", and {plan['advisory']}"
                               if "advisory" in plan else ""))
count, clean = {}, []
for s in [plan["entry"]] + plan["steps"]:
    t = a.technique(s["technique"])
    if not t:
        src = "NOT IN ATT&CK"
    elif s["tactic"] not in [p["phase_name"]
                             for p in t["kill_chain_phases"]]:
        src = "WRONG TACTIC"
    elif s["technique"] in mine:
        src = "group"
    elif s["technique"] in tools:
        src = "via " + tools[s["technique"]]
    else:
        src = s.get("source", "UNEXPLAINED")
    count[src.split()[0]] = count.get(src.split()[0], 0) + 1
    if s.get("clean"):
        clean.append(s["id"])
    print(f"{s['id']:<3}{s['technique']:<10}"
          f"{t['name'] if t else '?':<46}{src}")
print(", ".join(f"{count.get(k, 0)} {w}" for k, w in (
    ("group", "from the group"), ("via", "from its programs"),
    ("advisory", "from the advisory"), ("ours", "our own"))))
print("steps that change something, with a cleanup:", " ".join(clean))
