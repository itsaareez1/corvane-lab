#!/usr/bin/env python3
"""deliver.py: write out/control-matrix.md, the matrix for Corvane.

One line per Annex A control with a finding that isn't closed, one
per PCI DSS requirement in scope, and a last section that says what
the matrix can't tell its reader. It names findings by number only.
"""
import os

import mapper

findings, _ = mapper.load()
iso = mapper.controls("iso")
pci = mapper.controls("pci")
cover = {r[0]: r[1:] for r in mapper.rows("coverage.tsv")}
op = [f for f in findings if f["status"] not in mapper.CLOSED]
used = {c for f in findings for c in f["iso"]}
L = ["# CORV-2027-01: control mapping matrix", "",
     "Findings of the 2027 tests against ISO/IEC 27001:2022 "
     "(Annex A) and PCI DSS v4.0.1. Status of findings: 16 July 2027. "
     "Confidential: for Corvane only.", "",
     f"{len(findings)} findings, {len(op)} not closed. "
     f"{sum(1 for f in findings if f['how'] == 'hand')} findings "
     "mapped by hand, the others by rule.", "",
     "## Annex A controls with findings that are not closed", "",
     "| Control | About (our words) | All | Not closed | Worst | "
     "Findings not closed |", "|---|---|--:|--:|---|---|"]
for cid in mapper.order("iso"):
    fs = [f for f in findings if cid in f["iso"]]
    o = [f for f in fs if f["status"] not in mapper.CLOSED]
    if o:
        L.append(f"| {cid} | {iso[cid][2]} | {len(fs)} | {len(o)} | "
                 f"{mapper.worst(o)} | "
                 + " ".join(f["id"] for f in o) + " |")
ins = [f for f in findings if f["scope"] != "out"]
L += ["", "## PCI DSS requirements (the shop and what it depends on)",
      "", f"{len(ins)} findings are in systems in scope or connected.",
      "", "| Req. | About (our words) | All | Retested | Reported "
      "fixed | Not closed |", "|---|---|--:|--:|--:|---|"]
for rid in mapper.order("pci"):
    fs = [f for f in ins if rid in f["pci"]]
    if fs:
        n = [sum(1 for f in fs if f["status"] == s)
             for s in ("retested", "fixed")]
        rest = [f["id"] for f in fs if f["status"] not in mapper.CLOSED]
        L.append(f"| {rid} | {pci[rid][1]} | {len(fs)} | {n[0]} | "
                 f"{n[1]} | {' '.join(rest) or '-'} |")
L += ["", "## What this matrix can't tell you", "",
      "- It is built from a penetration test. A test looks where its "
      "scope lets it look. A control without a finding was not shown "
      "to work.",
      f"- Of Annex A's 93 controls, {len(used)} have findings. "
      f"{93 - len(iso)} were never in reach of the tests (most of the "
      "organizational, people and physical ones).",
      "- Controls in our list without a finding:"]
for cid in mapper.order("iso"):
    if cid not in used:
        t, note = cover.get(cid, ["?", "no note"])
        L.append(f"    - {cid} (tested: {t}). {note}.")
L += ["- A finding is mapped to the control that failed, by our "
      "judgment. An auditor may place it elsewhere. The reasons are "
      "in by-hand.tsv.",
      "- The mapping is to the standards' numbers. The descriptions "
      "are ours, not the standards' text.", ""]
os.makedirs(os.path.join(mapper.HERE, "out"), exist_ok=True)
open(os.path.join(mapper.HERE, "out", "control-matrix.md"),
     "w").write("\n".join(L))
print(f"out/control-matrix.md: written ({len(L)} lines)")
