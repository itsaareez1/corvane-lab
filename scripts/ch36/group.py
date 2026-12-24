#!/usr/bin/env python3
"""What does MITRE ATT&CK know about a group?
  group.py NAME      its techniques, in the order of an attack
  group.py --top N   the N techniques that the most groups use
  group.py --size    how big the collection is"""
import collections
import sys

from attack import Attack, number

a = Attack()
what = sys.argv[1] if len(sys.argv) > 1 else ""
if what == "--size":
    subs = sum(t.get("x_mitre_is_subtechnique", False)
               for t in a.techniques)
    print(f"ATT&CK Enterprise {a.version}: {len(a.tactics)} tactics, "
          f"{len(a.techniques) - subs} techniques, {subs} sub-techniques, "
          f"{len(a.groups)} groups")
elif what == "--top":
    n = collections.Counter()
    for g in a.groups:
        for t in set(number(t) for t in a.used_by(g)):
            n[t] += 1
    for num, k in n.most_common(int(sys.argv[2])):
        t = a.technique(num)
        print(f"{k:>4} groups  {num:<10} {t['name']}")
elif what:
    g = a.group(what)
    if not g:
        sys.exit("no group of that name")
    also = [x for x in g.get("aliases", []) if x != g["name"]]
    print(f"{g['name']} ({number(g)})" +
          (", also called " + ", ".join(also) if also else ""))
    tech = sorted(a.used_by(g), key=lambda t: (
        a.tactics.index(a.first_tactic(t)), number(t)))
    tools = a.used_by(g, "tool") + a.used_by(g, "malware")
    print(f"ATT&CK {a.version}, entry last changed {g['modified'][:10]}: "
          f"{len(tech)} techniques, {len(tools)} programs")
    last = ""
    for t in tech:
        tac = a.first_tactic(t)
        print(f"{tac if tac != last else '':<21}{number(t):<10} {t['name']}")
        last = tac
    print("programs: " + ", ".join(sorted(t["name"] for t in tools)))
else:
    print(__doc__)
