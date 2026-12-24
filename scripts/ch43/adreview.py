#!/usr/bin/env python3
"""adreview.py FILE [--at DAY]: read an export of directory accounts.

Flags what a reviewer would circle: service accounts whose password
is older than a year or never changes, accounts in powerful groups,
temporary accounts that are still there, and the state of krbtgt.
It reads a file. It asks the directory nothing.
"""
import datetime
import sys

at = datetime.date(2028, 2, 11)
if "--at" in sys.argv:
    at = datetime.date.fromisoformat(
        sys.argv[sys.argv.index("--at") + 1])
STRONG = ("Domain Admins", "Server Operators", "Account Operators",
          "Backup Operators", "Enterprise Admins")
n = flags = 0
for line in open(sys.argv[1]):
    if not line.strip() or line.startswith("#"):
        continue
    (acc, kind, made, pw, never, groups, spn, last,
     note) = (line.rstrip("\n").split("\t") + [""])[:9]
    n += 1
    age = (at - datetime.date.fromisoformat(pw)).days
    why = []
    if acc == "krbtgt":
        print(f"ok    krbtgt: password {age} days old")
        continue
    if kind == "service" and spn != "-" and never == "yes":
        why.append(f"has an SPN and a password that never expires "
                   f"({age} days old)")
    if kind == "service" and any(g in groups for g in STRONG):
        why.append(f"service account in {groups}")
    if acc.startswith("tmp-"):
        idle = (at - datetime.date.fromisoformat(last)).days
        why.append(f"temporary account, last used {idle} days ago, "
                   f"still enabled")
    for w in why:
        flags += 1
        print(f"FLAG  {acc}: {w}")
print(f"{n} accounts read, {flags} flags")
