#!/usr/bin/env python3
"""map.py [--why] ID... | --write: controls for findings.

map.py F21 F125       the controls of two findings
map.py --why F21      and which rules or which person chose them
map.py --write        the whole matrix, to out/matrix.tsv
"""
import os
import sys

import mapper

args = sys.argv[1:]
findings, _ = mapper.load()
by_id = {f["id"]: f for f in findings}
if "--write" in args:
    os.makedirs(os.path.join(mapper.HERE, "out"), exist_ok=True)
    path = os.path.join(mapper.HERE, "out", "matrix.tsv")
    with open(path, "w") as out:
        out.write("id\trating\tstatus\tiso\tpci\tcsf\thow\n")
        for f in findings:
            pci = " ".join(f["pci"]) or \
                ("out of scope" if f["scope"] == "out" else "-")
            out.write("\t".join([
                f["id"], f["severity"], f["status"], " ".join(f["iso"]),
                pci, " ".join(f["csf"]), f["how"]]) + "\n")
    hand = sum(1 for f in findings if f["how"] == "hand")
    print(f"out/matrix.tsv: {len(findings)} findings, "
          f"{hand} mapped by hand, {len(findings) - hand} by rule")
    sys.exit()
why = "--why" in args
for fid in [a for a in args if not a.startswith("--")]:
    f = by_id.get(fid) or sys.exit(f"{fid}: not in the register")
    print(f"{f['id']}  {f['severity']}, {f['status']}  "
          f"{mapper.reg.shown(f['title'])[:50]}")
    print("  ISO 27001  " + (" ".join(f["iso"]) or "-"))
    if f["scope"] == "out":
        print("  PCI DSS    out of scope")
    else:
        print("  PCI DSS    " + (" ".join(f["pci"]) or "-")
              + ("  (connected system)" if f["scope"] != "in" else ""))
    print("  CSF 2.0    " + (" ".join(f["csf"]) or "-"))
    if why:
        for r in f["rules"]:
            print("  rule:      " + r)
        if f["how"] == "hand":
            print("  by hand:   " + f["why"])
