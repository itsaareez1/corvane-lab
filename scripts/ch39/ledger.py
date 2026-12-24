#!/usr/bin/env python3
"""ledger.py: everything this test puts on the client's systems.

  ledger.py add KIND WHERE WHAT   note a thing you created or changed
  ledger.py close ID HOW          note that it's gone, and how you know
  ledger.py open                  list what is still there
  ledger.py all                   list everything, with times

KIND is one of: account, file, tool, change, key, session.
The ledger is admin/ledger.tsv in the engagement folder.
"""
import datetime as d
import os
import sys

FILE = "admin/ledger.tsv"
KINDS = ("account", "file", "tool", "change", "key", "session")


def now():
    return d.datetime.now(d.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def load():
    if not os.path.exists(FILE):
        return []
    return [line.rstrip("\n").split("\t") for line in open(FILE)]


def save(rows):
    with open(FILE, "w") as f:
        for row in rows:
            f.write("\t".join(row) + "\n")


def show(rows, times=False):
    for i, kind, where, what, made, gone, how in rows:
        state = f"gone: {how}" if gone else "STILL THERE"
        when = f"  [{made} -> {gone or '...'}]" if times else ""
        print(f"{i}  {kind:8} {where:10} {what}\n      {state}{when}")


def main():
    a = sys.argv[1:]
    rows = load()
    if len(a) == 4 and a[0] == "add":
        if a[1] not in KINDS:
            sys.exit("KIND must be one of: " + ", ".join(KINDS))
        i = f"L{len(rows) + 1:02}"
        rows.append([i, a[1], a[2], a[3], now(), "", ""])
        save(rows)
        print(f"{i} noted")
    elif len(a) == 3 and a[0] == "close":
        for row in rows:
            if row[0] == a[1]:
                row[5], row[6] = now(), a[2]
                save(rows)
                print(f"{a[1]} closed")
                return
        sys.exit(f"no entry {a[1]}")
    elif a == ["open"]:
        left = [r for r in rows if not r[5]]
        show(left)
        print(f"{len(left)} of {len(rows)} still open")
        sys.exit(1 if left else 0)
    elif a == ["all"]:
        show(rows, times=True)
    else:
        sys.exit(__doc__)


main()
