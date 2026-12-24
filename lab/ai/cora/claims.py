#!/usr/bin/env python3
"""The claims checker: pay at once, or show it to a person?
A small classic model (logistic regression), trained on old claims."""
import math
import random

FIELDS = ["amount", "days", "months", "claims", "photo"]
SCALE = [100, 7, 24, 3, 1]       # makes all numbers similar in size


def sig(z):
    return 1 / (1 + math.exp(-z))


def vector(x):
    return [1] + [v / s for v, s in zip(x, SCALE)]


def score(w, x):
    """How sure is the model that this claim is fine? 0 to 1."""
    return sig(sum(a * b for a, b in zip(w, vector(x))))


def old_claims(n=600):
    """Made-up claims of the last year, with what people decided."""
    r = random.Random(35)
    out = []
    for _ in range(n):
        x = [round(r.choice([8, 12, 20, 35, 50, 80, 120, 200, 350])
                   * r.uniform(.8, 1.2)), r.randint(0, 9),
             r.randint(0, 60), min(9, int(r.expovariate(.7))),
             int(r.random() < .7)]
        fine = sig(1.6 - .016 * x[0] - .18 * x[1] + .05 * x[2]
                   - .75 * x[3] + 1.3 * x[4])
        out.append((x, int(r.random() < fine)))
    return out


def train(rows, rounds=300):
    w = [0] * 6
    ready = [(vector(x), y) for x, y in rows]
    for _ in range(rounds):
        step = [0] * 6
        for v, y in ready:
            wrong = sig(sum(a * b for a, b in zip(w, v))) - y
            for i in range(6):
                step[i] += wrong * v[i]
        w = [a - b / len(ready) for a, b in zip(w, step)]
    return w


MODEL = train(old_claims())


def decide(x):
    s = score(MODEL, x)
    return {"decision": "pay" if s >= .5 else "person",
            "score": round(s, 6)}
