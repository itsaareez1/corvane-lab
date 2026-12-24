#!/usr/bin/env python3
"""invdiff.py INVENTORY UPFILE [OWN...]: the inventory against a scan.

UPFILE holds lines of "nmap -sn -oG -" output. OWN are our own
addresses, which are left out. Prints what answers and isn't listed,
and what is listed and doesn't answer.
"""
import ipaddress
import re
import sys

inv = {}
for line in open(sys.argv[1]):
    if line.strip() and not line.startswith("#"):
        a, name, what, owner = line.rstrip("\n").split("\t")
        inv[a] = (name, what, owner)
scan = open(sys.argv[2]).read()
up = set(re.findall(r"Host: (\S+) .*Status: Up", scan))
up -= set(sys.argv[3:])
nets = {ipaddress.ip_network(a + "/24", strict=False) for a in up}
listed = {a for a in inv
          if any(ipaddress.ip_address(a) in n for n in nets)}
key = ipaddress.ip_address
print(f"{len(up)} addresses answer; the inventory lists {len(listed)} "
      "in this network")
for a in sorted(up & listed, key=key):
    print(f"  ok       {a:12} {inv[a][0]:13} {inv[a][2]}")
for a in sorted(up - listed, key=key):
    print(f"  UNKNOWN  {a:12} answers, and isn't in the inventory")
for a in sorted(listed - up, key=key):
    print(f"  SILENT   {a:12} {inv[a][0]:13} listed, no answer")
