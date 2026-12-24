#!/usr/bin/env python3
"""Compare Corvane's asset register with the addresses that answered
a discovery scan. Chapter 13.

  nmap -sn -n 10.10.20.0/24 --exclude 10.10.20.1,10.10.20.60,10.10.20.250 \
       -oG live.gnmap
  ./reconcile.py assets.csv live.gnmap

Addresses left out with --exclude (read from the scan's own header)
can't answer, so they're reported as excluded, not as missing.
Addresses in IGNORE are known and not Corvane's assets: the lab's
practice apps and the testers' own machines.
"""
import csv
import re
import sys

IGNORE = {
    "10.10.20.31": "lab practice app (Juice Shop)",
    "10.10.20.32": "lab practice app (DVWA)",
    "10.10.20.98": "tester: Greenbone",
    "10.10.20.99": "tester: Kali",
}


def main(register, gnmap):
    assets = {row["ip"]: row for row in csv.DictReader(open(register))}
    text = open(gnmap).read()
    live = set(re.findall(r"^Host: (\S+) .*Status: Up", text, re.M))
    m = re.search(r"--exclude (\S+)", text)
    excluded = set(m.group(1).split(",")) if m else set()
    print("Live and registered:")
    for ip in sorted(live & assets.keys(), key=lambda a: int(a.split(".")[3])):
        a = assets[ip]
        print(f"  {ip:<13} {a['id']}  {a['host']:<13} tier {a['tier']}")
    print("Live but NOT in the register:")
    for ip in sorted(live - assets.keys() - IGNORE.keys(),
                     key=lambda a: int(a.split(".")[3])):
        print(f"  {ip:<13} ?")
    print("Registered but not seen:")
    for ip in sorted(assets.keys() - live, key=lambda a: int(a.split(".")[3])):
        a = assets[ip]
        why = "excluded from the scan" if ip in excluded else a["status"]
        print(f"  {ip:<13} {a['id']}  {a['host']:<13} {why}")
    print("Ignored:", ", ".join(sorted(live & IGNORE.keys())))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
