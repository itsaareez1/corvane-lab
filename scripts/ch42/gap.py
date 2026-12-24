#!/usr/bin/env python3
"""gap.py [ROLE] [--me FILE]: your levels against a role's profile.

Without a role: how far you are from each of the six, in levels
still to climb. With a role: the areas where you're below it, and the
chapters that teach them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def rows(name):
    for line in open(os.path.join(HERE, name)):
        if line.strip() and not line.startswith("#"):
            yield line.rstrip("\n").split("\t")


args = sys.argv[1:]
mine = "me.tsv"
if "--me" in args:
    mine = args[args.index("--me") + 1]
    args = [a for a in args if a not in ("--me", mine)]
areas = {r[0]: r for r in rows("skills.tsv")}
me = {r[0]: int(r[1]) for r in rows(mine)}
roles = {r[0]: dict(zip(areas, map(int, r[1:])))
         for r in rows("roles.tsv")}
missing = sorted(set(areas) - set(me))
if missing:
    sys.exit("no level for: " + " ".join(missing))
if not args:
    print("role                 levels to climb  areas below")
    for name, want in roles.items():
        short = {a: want[a] - me[a] for a in areas if me[a] < want[a]}
        print(f"{name:20} {sum(short.values()):15}  "
              f"{' '.join(short) or '-'}")
    sys.exit()
want = roles.get(args[0]) or sys.exit(
    "roles: " + " ".join(roles))
print(f"{args[0]}: area, you, role, chapters")
n = 0
for a in areas:
    if me[a] < want[a]:
        n += want[a] - me[a]
        print(f"  {a} {areas[a][1][:44]:44} {me[a]} -> {want[a]}  "
              f"Ch {areas[a][2]}")
over = [a for a in areas if me[a] > want[a]]
print(f"{n} level{'s' * (n != 1)} to climb. Above the profile in: "
      f"{' '.join(over) or 'nothing'}")
