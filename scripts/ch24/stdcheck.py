#!/usr/bin/env python3
"""Check a server's facts against Corvane's Server Build Standard.

usage: stdcheck.py build-standard.csv SERVER.facts"""
import csv
import sys

facts = dict(line.rstrip("\n").split("=", 1)
             for line in open(sys.argv[2]) if "=" in line)
failed = 0
for row in csv.DictReader(open(sys.argv[1])):
    got = facts.get(row["key"], "") or "(not set)"
    ok = got.lower() == row["want"].lower()
    failed += not ok
    print(f'{row["id"]}  {"PASS" if ok else "FAIL"}  {row["text"]}'
          + ("" if ok else f'\n           found {got}, want {row["want"]}'))
print(f"{failed} of the standard's checks failed")
