#!/usr/bin/env python3
"""Offline, with the stolen model: how do I get my claim paid?"""
import json

from claims import FIELDS, score

w = json.load(open("stolen.json"))
claim = [180, 3, 2, 2, 0]
print(dict(zip(FIELDS, claim)), round(score(w, claim), 2))
for change in ({"photo": 1}, {"photo": 1, "days": 0},
               {"photo": 1, "days": 0, "claims": 0}):
    x = [change.get(f, v) for f, v in zip(FIELDS, claim)]
    print(change, round(score(w, x), 2))
x[0] = 1
while score(w, x) >= .5:
    x[0] += 1
print("paid without a person up to", x[0] - 1, "EUR")
