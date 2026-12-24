#!/usr/bin/env python3
"""risks.py [ID]: the business risks, and the findings behind each.

risks.tsv holds one risk per line: id, name, likelihood and impact
when the findings were made, likelihood and impact now (each 1 to 4,
on Corvane's own scale), and the finding numbers behind it. The
numbers are the report author's judgment. The counts beside them come
from the register.
"""
import sys

import reg


def band(n):
    return ("low" if n <= 3 else "medium" if n <= 6
            else "high" if n <= 9 else "very high")


findings = {f["n"]: f for f in reg.load()[0]}
want = sys.argv[1] if len(sys.argv) > 1 else None
if not want:
    print("risk                                 then        now"
          "         closed")
for rid, name, l0, i0, l1, i1, nums in reg.rows("risks.tsv"):
    fs = [findings[int(n)] for n in nums.split()]
    done = [f for f in fs if f["status"] in reg.CLOSED]
    then, now = int(l0) * int(i0), int(l1) * int(i1)
    if not want:
        print(f"{rid} {name:32} {then:2} {band(then):9} "
              f"{now:2} {band(now):9} {len(done):2} of {len(fs)}")
    elif want == rid:
        print(f"{rid}  {name}")
        print(f"then: likelihood {l0} x impact {i0} = {then} "
              f"({band(then)})")
        print(f"now:  likelihood {l1} x impact {i1} = {now} "
              f"({band(now)})")
        for f in fs:
            print(f"  {f['id']:5} {f['severity']:8} {f['status']:9}"
                  f" {reg.shown(f['title'])[:44]}")
