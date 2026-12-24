#!/usr/bin/env python3
"""year.py [--after]: one year on, in numbers.

Compares the findings of 2027 with those of 2028, says what became
of last year's, and where this year's came from. --after counts
with the retest of March.
"""
import sys

import reg43

after = "--after" in sys.argv
old, new, names = reg43.load(after)
print("                     2027   2028")
print(f"Findings made        {len(old):4}   {len(new):4}")
for s in reg43.SEV:
    a = sum(f["severity"] == s for f in old)
    b = sum(f["severity"] == s for f in new)
    print(f"  {s:18} {a:4}   {b:4}")
st = {}
for f in old:
    k = "closed" if f["status"] in reg43.CLOSED else f["status"]
    st[k] = st.get(k, 0) + 1
print("\nThe 210 of 2027 today: " + ", ".join(
    f"{k} {st.get(k, 0)}" for k in ("closed", "accepted", "partly",
                                    "open")))
back = [f["id"] for f in old if "again" in f["note"]]
if back:
    print("  closed last year and open again: " + " ".join(back))
by = {}
for f in new:
    by.setdefault(names[f["cause"]], []).append(f["id"])
print("\nThe new findings by cause:")
for name, ids in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print(f"  {len(ids)}  {name:42} {' '.join(ids)}")
par = [f for f in new if f["parent"]]
print(f"\nWith a parent of the same kind in 2027: {len(par)} of "
      f"{len(new)}")
for f in par:
    p = next(x for x in old if x["id"] == f["parent"])
    print(f"  {f['id']} after {p['id']:4} {p['title'][:50]}")
if after:
    c = sum(f["status"] in reg43.CLOSED for f in new)
    print(f"\nAfter the retest: {c} of {len(new)} new findings "
          "closed; " + ", ".join(
              f"{f['id']} {f['status']}" for f in new
              if f["status"] not in reg43.CLOSED))
