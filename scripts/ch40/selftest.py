#!/usr/bin/env python3
"""selftest.py: does cvss31.py give the scores that FIRST printed?"""
import cvss31

KEYS = ["AV", "AC", "PR", "UI", "S", "C", "I", "A"]
bad = n = 0
for line in open("first-examples.tsv"):
    if line.startswith("#") or not line.strip():
        continue
    cve, values, want, what = line.rstrip("\n").split("\t")
    vector = "/".join(f"{k}:{v}" for k, v in zip(KEYS, values.split("/")))
    got = cvss31.score(vector)
    n += 1
    if got != float(want):
        bad += 1
        print(f"DIFFERS {cve}: {got}, FIRST prints {want}  {vector}")
print(f"{n} examples, {n - bad} agree, {bad} differ")
