#!/usr/bin/env python3
"""check43.py: is the engagement CORV-2028-01 complete?

Checks what a machine can: the package's files, a write-up for
every new finding that agrees with the register and with its own
CVSS vector, evidence that exists, the three documents, and no line
of never-print.txt anywhere in notes, write-ups or documents. It
can't tell whether the report is true or the board will listen.
"""
import os
import sys

import yaml

import reg43

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ch40"))
import cvss31  # noqa: E402

E = os.path.join(HERE, "CORV-2028-01")
bad = []
for f in ("admin/authorization.md", "admin/roe.md", "admin/contacts.md",
          "admin/windows.txt", "admin/stop.md", "admin/engagement.txt",
          "scope/scope.txt", "scope/exclude.txt"):
    if not os.path.exists(os.path.join(E, f)):
        bad.append(f"package: {f} is missing")
ex = open(os.path.join(E, "scope", "exclude.txt")).read()
if "10.43.0.30" not in ex:
    bad.append("scope/exclude.txt: the supplier's kiosk isn't on it")
old, new, _ = reg43.load(True)
NEED = ("id", "title", "severity", "where", "found", "summary",
        "evidence", "impact", "fix", "retest")
for f in new:
    path = os.path.join(E, "report", "findings", f["id"] + ".yaml")
    if not os.path.exists(path):
        bad.append(f"{f['id']}: no write-up")
        continue
    w = yaml.safe_load(open(path))
    for k in NEED:
        if not str(w.get(k, "")).strip():
            bad.append(f"{f['id']}: no '{k}'")
    if w.get("severity") != f["severity"]:
        bad.append(f"{f['id']}: rated {w.get('severity')}, register "
                   f"says {f['severity']}")
    if w.get("cvss"):
        s = cvss31.score(w["cvss"])
        if abs(s - float(w.get("score", 0))) > 0.01:
            bad.append(f"{f['id']}: the vector gives {s}, the "
                       f"write-up says {w.get('score')}")
        if cvss31.band(s) != w.get("severity") and \
                not w.get("severity-reason"):
            bad.append(f"{f['id']}: rating differs from the score's "
                       "word, and no reason is given")
    ev = os.path.join(E, str(w.get("evidence", "")))
    if w.get("evidence") and not os.path.exists(ev):
        bad.append(f"{f['id']}: evidence {w['evidence']} not found")
    if len(str(w.get("summary", "")).split()) > 90:
        bad.append(f"{f['id']}: the summary is over 90 words")
for d in ("report", "deck", "letter"):
    if not os.path.exists(os.path.join(E, "out", d + ".md")):
        bad.append(f"out/{d}.md isn't built")
secrets = [x.strip() for p in (HERE, os.path.join(HERE, "..", "ch40"))
           for x in open(os.path.join(p, "never-print.txt"))
           if x.strip() and not x.startswith("#")]
for folder in ("notes", "report", "out", "evidence"):
    for top, _, files in os.walk(os.path.join(E, folder)):
        for name in files:
            try:
                text = open(os.path.join(top, name)).read()
            except UnicodeDecodeError:
                continue
            if any(s in text for s in secrets):
                rel = os.path.relpath(os.path.join(top, name), E)
                bad.append(f"{rel}: holds a secret from never-print.txt")
for b in bad:
    print(b)
print("The engagement is complete." if not bad else f"{len(bad)} to fix.")
