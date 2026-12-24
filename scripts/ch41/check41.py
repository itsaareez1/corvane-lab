#!/usr/bin/env python3
"""check41.py: is the matrix fit to leave the building?

Checks by-hand.tsv and the two pages in out/. Prints what's wrong,
and "The matrix is complete." when nothing is.
"""
import os
import re
import sys

import mapper

bad = []
findings, _ = mapper.load()
for f in findings:
    if f["status"] in mapper.CLOSED:
        continue
    if f["how"] != "hand":
        bad.append(f"{f['id']}: not closed, and nobody has looked at "
                   "the rules' guess")
        continue
    if len(f["why"].split()) < 3:
        bad.append(f"{f['id']}: the reason is missing or too short")
    if not f["iso"]:
        bad.append(f"{f['id']}: no Annex A control at all")
    if len(f["iso"]) > 4:
        bad.append(f"{f['id']}: {len(f['iso'])} controls; choose the "
                   "ones that failed")
    if f["scope"] != "out" and not f["pci"]:
        bad.append(f"{f['id']}: in PCI DSS scope, but no requirement")
secrets = [w.strip() for w in open(os.path.join(
    mapper.HERE, "..", "ch40", "never-print.txt"))
    if w.strip() and not w.startswith("#")]
titles = [f["title"] for f in findings]
for name in ("ssr-answer.md", "control-matrix.md"):
    path = os.path.join(mapper.HERE, "out", name)
    if not os.path.exists(path):
        bad.append(f"out/{name}: not written yet")
        continue
    text = open(path).read()
    if any(s in text for s in secrets):
        bad.append(f"out/{name}: holds a secret")
    if name == "ssr-answer.md":
        if any(t in text for t in titles):
            bad.append(f"out/{name}: holds a finding's title")
        if re.search(r"\bF\d+\b", text):
            bad.append(f"out/{name}: names findings by number; the "
                       "retailer gets counts, ratings and dates")
    if name == "control-matrix.md" and "What this matrix" not in text:
        bad.append(f"out/{name}: the section on limits is missing")
for b in bad[:12]:
    print(b)
if len(bad) > 12:
    print(f"... and {len(bad) - 12} more")
print("The matrix is complete." if not bad
      else f"{len(bad)} things to fix.")
sys.exit(1 if bad else 0)
