#!/usr/bin/env python3
"""Rebuild the claims checker from its answers. Six questions, six
unknown weights: that's school algebra."""
import json
import math
import urllib.request

from claims import FIELDS, SCALE, score, vector


def ask(x):
    r = urllib.request.Request(
        "http://assist.corvane.example:8080/api/claim",
        json.dumps(dict(zip(FIELDS, x))).encode(),
        {"Authorization": "Bearer test-a"})
    return json.load(urllib.request.urlopen(r, timeout=20))


def solve(rows):
    """Gauss: six equations with six unknowns."""
    n = len(rows)
    for i in range(n):
        k = max(range(i, n), key=lambda j: abs(rows[j][i]))
        rows[i], rows[k] = rows[k], rows[i]
        rows[i] = [v / rows[i][i] for v in rows[i]]
        for j in range(n):
            if j != i:
                f = rows[j][i]
                rows[j] = [a - f * b for a, b in zip(rows[j], rows[i])]
    return [r[-1] for r in rows]


base = [20, 1, 6, 1, 0]
rows = []
for i in range(6):
    x = list(base)
    if i:
        x[i - 1] += [100, 5, 24, 3, 1][i - 1]
    s = ask(x)["score"]
    rows.append(vector(x) + [math.log(s / (1 - s))])
    print(dict(zip(FIELDS, x)), "->", s)
w = solve(rows)
print("\nstolen weights, per unit:")
for f, a, s in zip(FIELDS, w[1:], SCALE):
    print(f"  {f:7}{a / s:+.4f}")
json.dump(w, open("stolen.json", "w"))
test = [180, 3, 2, 2, 0]
print("\na new claim, stolen model:", round(score(w, test), 6))
print("a new claim, real checker:", ask(test)["score"])
