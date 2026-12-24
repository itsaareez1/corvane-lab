#!/usr/bin/env python3
"""plan.py [--at DAY] [--after]: the remediation plan, by owner.

For each new finding: its owner, the day Corvane's Remediation
Policy gives it, and where it stands on DAY. Old findings that are
still open appear without a new date: theirs has passed.
"""
import datetime
import sys

import reg43

at = datetime.date(2028, 2, 25)
if "--at" in sys.argv:
    at = datetime.date.fromisoformat(
        sys.argv[sys.argv.index("--at") + 1])
after = "--after" in sys.argv
old, new, _ = reg43.load(after)
owners = {}
for f in new + [x for x in old if x["status"] in ("open", "partly")]:
    owners.setdefault(f["owner"], []).append(f)
late = 0
print(f"Plan on {at}")
for who in sorted(owners, key=lambda w: -len(owners[w])):
    print(f"\n{who}")
    for f in sorted(owners[who], key=lambda f: f["n"]):
        if "due" not in f:
            print(f"  {f['id']:5} {f['severity']:7} from 2027      "
                  f"{f['status']}")
            continue
        if f["status"] in reg43.CLOSED:
            word = f"fixed {f['fixed']}, retested"
            if f["fixed"] > f["due"]:
                word += ", late"
        elif at > f["due"]:
            word = f"{f['status']}, LATE by {(at - f['due']).days} days"
            late += 1
        else:
            word = f"{f['status']}, {(f['due'] - at).days} days left"
        print(f"  {f['id']:5} {f['severity']:7} due {f['due']}  {word}")
print(f"\n{late} new finding{'s' * (late != 1)} past the policy's day")
