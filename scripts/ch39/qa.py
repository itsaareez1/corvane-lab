#!/usr/bin/env python3
"""qa.py FINDINGS.yaml: the checks a machine can make on draft findings.

Run it in the engagement folder. It reads the findings file, the scope
files in scope/ and the evidence in evidence/, and lists what a
reviewer shouldn't have to find by eye. It changes nothing.
"""
import hashlib
import ipaddress
import os
import re
import sys

import yaml

import cvss31

NEED = ["title", "severity", "asset", "evidence", "steps", "fix"]
SECRET = re.compile(r"(?i)\b(password|passphrase|secret|pin)\b\s*"
                    r"(is|was|[:=])\s*(?!\[REDACTED\])\S+")


def nets(name):
    out = []
    path = os.path.join("scope", name)
    if not os.path.exists(path):
        return out
    for line in open(path):
        line = line.split("#")[0].strip()
        if line:
            out.append(line)
    return out


def in_list(asset, items):
    for item in items:
        try:
            net = ipaddress.ip_network(item)
            if ipaddress.ip_address(asset) in net:
                return True
        except ValueError:
            if asset == item:
                return True
    return False


def manifest():
    known = {}
    path = "evidence/MANIFEST.sha256"
    if os.path.exists(path):
        for line in open(path):
            digest, name = line.split(None, 1)
            known[name.strip().removeprefix("./")] = digest
    return known


def check(f, scope, excluded, known):
    """Yield one sentence for each thing that's wrong with finding f."""
    for key in NEED:
        if not f.get(key):
            yield f"no {key}"
    asset = str(f.get("asset", "")).split()[0] if f.get("asset") else ""
    if asset and in_list(asset, excluded):
        yield f"asset {asset} is on the exclusion list"
    elif asset and not in_list(asset, scope):
        yield f"asset {asset} isn't in the scope file"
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
                       f"vector's {cvss31.band(real)}, and no reason is "
                       "given")
    elif not f.get("cvss-reason"):
        yield "no CVSS vector, and no reason why there is none"
    if len(f.get("steps") or []) == 1:
        yield "one step only: could a stranger reproduce this?"
    for name in f.get("evidence") or []:
        path = os.path.join("evidence", name)
        if not os.path.exists(path):
            yield f"evidence file {name} doesn't exist"
        elif name not in known:
            yield f"evidence file {name} isn't in the manifest"
        elif hashlib.sha256(open(path, "rb").read()).hexdigest() \
                != known[name]:
            yield f"evidence file {name} changed after the manifest"
    text = yaml.safe_dump(f)
    if SECRET.search(text):
        yield "a secret seems to be written out in the text"


def main():
    findings = yaml.safe_load(open(sys.argv[1]))
    scope = nets("scope.txt") + nets("names.txt")
    excluded, known = nets("exclude.txt"), manifest()
    bad, seen = 0, set()
    for f in findings:
        problems = list(check(f, scope, excluded, known))
        if f.get("id") in seen:
            problems.append("this id is used twice")
        seen.add(f.get("id"))
        print(f"{f.get('id', '?'):6}", "" if problems else "ok")
        for p in problems:
            print(f"       - {p}")
        bad += len(problems)
    print(f"{len(findings)} findings,",
          "1 thing to fix" if bad == 1 else f"{bad} things to fix")
    sys.exit(1 if bad else 0)


main()
