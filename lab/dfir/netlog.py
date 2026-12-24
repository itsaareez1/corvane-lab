#!/usr/bin/env python3
"""netlog.py FILE: print fakenet's log, one request a line."""
import json
import sys

for line in open(sys.argv[1]):
    r = json.loads(line)
    if r["kind"] == "dns":
        kind = {1: "A", 28: "AAAA"}.get(r["type"], r["type"])
        print(f"{r['t']:7.1f}  dns   {kind:<4} {r['name']}")
    else:
        print(f"{r['t']:7.1f}  http  {r['method']:<4} {r['host']}{r['path']}"
              f"  ({r['bytes']} bytes sent)")
