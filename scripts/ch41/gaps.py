#!/usr/bin/env python3
"""gaps.py: what the matrix can't say.

Lists the Annex A controls in this chapter's list that no finding
touches, with what coverage.tsv says about how far each was tested.
Then counts the controls that were never in reach of the tests.
"""
import textwrap

import mapper

findings, _ = mapper.load()
ctl = mapper.controls("iso")
cover = {r[0]: r[1:] for r in mapper.rows("coverage.tsv")}
used = {c for f in findings for c in f["iso"]}
print("Controls in the list with no finding:")
for cid in mapper.order("iso"):
    if cid not in used:
        tested, note = cover.get(cid, ["?", "no note: add one"])
        print(f"  {cid:5} tested: {tested}")
        print(textwrap.fill(note, 68, initial_indent="        ",
                            subsequent_indent="        "))
print(f"Controls with findings: {len(used)} of 93 in Annex A.")
print(f"Controls no test of 2027 could speak to: {93 - len(ctl)}.")
print("A control with no finding is not a control that works.")
