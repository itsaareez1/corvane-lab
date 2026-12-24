#!/usr/bin/env python3
"""check.py [FILE...]: machine checks on the written findings.

Without arguments it reads every file in report/findings/. Each file
is one finding in YAML. The checks compare a write-up with the
register, its score with its vector, its evidence with the manifest,
and its text with never-print.txt, the list of secrets that were
found during the engagement and must not appear in any document.
"""
import glob
import hashlib
import os
import re
import sys

import yaml

import cvss31
import reg

NEED = ["title", "severity", "where", "summary", "impact", "steps",
        "evidence", "fix", "status"]
HERE = os.path.dirname(os.path.abspath(__file__))


def manifest():
    known = {}
    path = os.path.join(HERE, "evidence", "MANIFEST.sha256")
    if os.path.exists(path):
        for line in open(path):
            digest, name = line.split(None, 1)
            known[name.strip().removeprefix("./")] = digest
    return known


def never():
    path = os.path.join(HERE, "never-print.txt")
    return [w.strip() for w in open(path)
            if w.strip() and not w.startswith("#")]


def check(f, register, known, secrets, raw):
    for key in NEED:
        if not f.get(key):
            yield f"no {key}"
    r = register.get(f.get("id"))
    if not r:
        yield "this id isn't in the register"
    else:
        if f.get("severity") != r["severity"]:
            yield (f"severity {f.get('severity')}, but the register "
                   f"says {r['severity']}")
        if f.get("status") != r["status"]:
            yield (f"status {f.get('status')}, but the register "
                   f"says {r['status']}")
    vector = f.get("cvss")
    if vector:
        try:
            real = cvss31.score(vector)
        except ValueError as e:
            yield f"CVSS vector: {e}"
        else:
            if f.get("score") != real:
                yield (f"score {f.get('score')} doesn't match its "
                       f"vector, which gives {real}")
            if f.get("severity") != cvss31.band(real) and \
                    not f.get("severity-reason"):
                yield (f"severity {f.get('severity')} differs from the "
                       f"vector's {cvss31.band(real)}, and no reason "
                       "is given")
    elif not f.get("cvss-reason"):
        yield "no CVSS vector, and no reason why there is none"
    if len(f.get("steps") or []) < 2:
        yield "fewer than two steps: could a stranger reproduce this?"
    for name in f.get("evidence") or []:
        path = os.path.join(HERE, "evidence", name)
        if not os.path.exists(path):
            yield f"evidence file {name} doesn't exist"
        elif name not in known:
            yield f"evidence file {name} isn't in the manifest"
        elif hashlib.sha256(open(path, "rb").read()).hexdigest() \
                != known[name]:
            yield f"evidence file {name} changed after the manifest"
    for item in f.get("fix") or []:
        if not isinstance(item, dict) or not item.get("who"):
            yield "a recommendation without an owner"
            break
    for s in secrets:
        if s in raw:
            yield "a secret from never-print.txt is written out"
            break
    if re.search(r"(?i)\b(could|might|may) (potentially|possibly)", raw):
        yield "hedged twice ('could potentially'): say what you saw"


def main():
    files = sys.argv[1:] or sorted(
        glob.glob(os.path.join(HERE, "report", "findings", "F*.yaml")),
        key=lambda p: int(re.search(r"F(\d+)", p).group(1)))
    register = {f["id"]: f for f in reg.load()[0]}
    known, secrets, bad = manifest(), never(), 0
    for path in files:
        raw = open(path).read()
        f = yaml.safe_load(raw)
        problems = list(check(f, register, known, secrets, raw))
        print(f"{f.get('id', '?'):6}", "" if problems else "ok")
        for p in problems:
            print(f"       - {p}")
        bad += len(problems)
    print(f"{len(files)} findings,",
          "1 thing to fix" if bad == 1 else f"{bad} things to fix")
    sys.exit(1 if bad else 0)


main()
