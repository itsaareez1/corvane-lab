#!/usr/bin/env python3
"""prio.py [--after]: in which order should the open work be done?

Ranks every finding that isn't closed or accepted, old and new, by
four things in this order: rating, who can reach it, whether
personal data is involved, and how small the fix is. The order of
the four is a judgment, and it's written here so that it can be
argued with.
"""
import sys

import reg43

EXP = ["internet", "partner", "inside", "people", "management"]
DATA = ["personal", "business", "none"]
EFF = ["S", "M", "L"]
old, new, _ = reg43.load("--after" in sys.argv)
todo = [f for f in old + new
        if f["status"] not in reg43.CLOSED + ("accepted",)]
todo.sort(key=lambda f: (reg43.SEV.index(f["severity"]),
                         EXP.index(f["exposure"]),
                         DATA.index(f["data"]), EFF.index(f["effort"]),
                         f["n"]))
print(" #  id    rating  reach       data      fix  owner")
for i, f in enumerate(todo, 1):
    print(f"{i:2}  {f['id']:5} {f['severity']:7} {f['exposure']:11} "
          f"{f['data']:9} {f['effort']:3}  {f['owner']}")
