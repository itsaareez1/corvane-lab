#!/usr/bin/env python3
"""ratings.py: rating, score and the score's word for each write-up.

One line for each finding in report/findings/. The last column says
whether the write-up explains a difference, or a missing vector.
"""
import glob
import os
import re

import yaml

import cvss31

HERE = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(HERE, "report", "findings",
                                      "F*.yaml")),
               key=lambda p: int(re.search(r"F(\d+)", p).group(1)))
print("id     rating    score  its word  explained")
for path in files:
    f = yaml.safe_load(open(path))
    if f.get("cvss"):
        s = cvss31.score(f["cvss"])
        word = cvss31.band(s)
        why = "" if word == f["severity"] else \
            "yes" if f.get("severity-reason") else "NO"
        print(f"{f['id']:6} {f['severity']:9} {s:5}  {word:9} {why}")
    else:
        why = "yes" if f.get("cvss-reason") else "NO"
        print(f"{f['id']:6} {f['severity']:9}     -  no vector {why}")
