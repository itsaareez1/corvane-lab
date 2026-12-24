#!/usr/bin/env python3
"""sectxt.py FILE [--at DAY]: read a security.txt as RFC 9116 asks.

Says whom to write to, and what is wrong with the file. --at sets
the day to compare the Expires field with (default: today).
"""
import datetime
import re
import sys

args = sys.argv[1:]
at = datetime.datetime.now(datetime.timezone.utc)
if "--at" in args:
    at = datetime.datetime.fromisoformat(
        args[args.index("--at") + 1] + "T00:00:00+00:00")
fields, bad = {}, []
for line in open(args[0]):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    m = re.match(r"([A-Za-z-]+):\s*(.+)$", line)
    if not m:
        bad.append(f"not a field: {line[:40]}")
        continue
    fields.setdefault(m.group(1).lower(), []).append(m.group(2))
for c in fields.get("contact", []):
    print("contact:  " + c)
    if not re.match(r"(mailto:|https://|tel:)", c):
        bad.append("a Contact is not a mailto:, https: or tel: URI")
if "contact" not in fields:
    bad.append("no Contact field: the file is not valid")
exp = fields.get("expires", [])
if len(exp) != 1:
    bad.append("Expires must appear exactly once")
else:
    try:
        when = datetime.datetime.fromisoformat(
            exp[0].replace("Z", "+00:00"))
        days = (when - at).days
        print(f"expires:  {exp[0]} ({days} days from "
              f"{at.date().isoformat()})")
        if days < 0:
            bad.append("the file has expired: its contacts may "
                       "be stale")
        elif days > 366:
            bad.append("Expires is more than a year away")
    except ValueError:
        bad.append(f"Expires is not a date and time: {exp[0]}")
for k in ("policy", "encryption", "acknowledgments", "canonical",
          "hiring", "preferred-languages"):
    for v in fields.get(k, []):
        print(f"{k + ':':9} {v}")
        if k != "preferred-languages" and v.startswith("http://"):
            bad.append(f"{k} uses http://; it must be https://")
for k in fields:
    if k not in ("contact", "expires", "policy", "encryption",
                 "acknowledgments", "canonical", "hiring",
                 "preferred-languages"):
        print(f"unknown field, ignored: {k}")
for b in bad:
    print("PROBLEM: " + b)
print("usable" if not bad else f"{len(bad)} problems")
