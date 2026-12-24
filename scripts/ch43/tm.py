#!/usr/bin/env python3
"""tm.py [--plan | --found]: the threat model of the returns flow.

Without arguments: the threats by element. --plan: the threats by
test day. --found: the model against the register at the end,
which is the honest test of a threat model.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HERE, "CORV-2028-01")


def rows(path):
    for line in open(path):
        if line.strip() and not line.startswith("#"):
            yield line.rstrip("\n").split("\t")


T = list(rows(os.path.join(E, "tm", "threats.tsv")))
mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode == "--plan":
    for day in ("network", "web", "api", "hosts", "cloud", "mail",
                "none"):
        mine = [t for t in T if t[4] == day]
        print(f"{day:8} " + " ".join(t[0] for t in mine))
    sys.exit()
if mode == "--found":
    found = {}
    for r in rows(os.path.join(HERE, "new-findings.tsv")):
        if r[0] != "id":
            for t in r[10].split():
                found.setdefault(t, []).append(r[0])
    for t, f in rows(os.path.join(E, "tm", "links.tsv")):
        found.setdefault(t, []).append(f)
    hit = [t for t in T if t[0] in found]
    untested = [t for t in T if t[4] == "none"]
    miss = [t for t in T if t[0] not in found and t[4] != "none"]
    print(f"{len(T)} threats in the model")
    print(f"  foreseen and found:        {len(hit)}")
    for t in hit:
        print(f"    {t[0]:4} {' '.join(found[t[0]]):9} {t[3][:52]}")
    print(f"  foreseen, tested, not so:  {len(miss)}")
    for t in miss:
        print(f"    {t[0]:4} {t[3][:62]}")
    print(f"  foreseen, not tested:      {len(untested)}")
    for t in untested:
        print(f"    {t[0]:4} {t[3][:62]}")
    un = [r for r in rows(os.path.join(HERE, "new-findings.tsv"))
          if r[0] != "id" and not r[10].strip("- ")]
    print(f"  found, never foreseen:     {len(un)}")
    for r in un:
        print(f"    {r[0]:4} {r[3][:62]}")
    sys.exit()
last = ""
for t in T:
    if t[1] != last:
        print(t[1])
        last = t[1]
    print(f"  {t[0]:4} {t[2]}  {t[3]}")
