#!/usr/bin/env python3
"""Poisoning through the back door: the checker learns every night
from the day's claims, and what it paid itself counts as right.
Offline, on a copy."""
from claims import old_claims, score, train


def limit(w):
    a = 1
    while score(w, [a + 1, 0, 2, 0, 1]) >= .5:
        a += 1
    return a


rows = old_claims()
top = limit(train(rows))
print(f"start     {len(rows)} claims, pays up to {top:3} EUR")
for night in range(1, 15):
    rows += [([top, 0, 2, 0, 1], 1)] * 12     # just below the limit
    top = limit(train(rows))
    if night in (1, 2, 3, 7, 14):
        print(f"night {night:2}  {len(rows)} claims, pays up to {top:3} EUR")
