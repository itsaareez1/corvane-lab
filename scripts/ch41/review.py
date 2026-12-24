#!/usr/bin/env python3
"""review.py [--all]: what a person still has to look at.

Lists the findings that are not closed and still carry the rules'
guess. With --all, the closed ones too. A finding with five or more
Annex A controls is marked with "!": a finding that touches
everything says nothing.
"""
import sys

import mapper

findings, _ = mapper.load()
todo = [f for f in findings if f["how"] == "rule"
        and ("--all" in sys.argv or f["status"] not in mapper.CLOSED)]
for f in todo:
    mark = "!" if len(f["iso"]) >= 5 else " "
    print(f"{f['id']:5}{mark} {' '.join(f['iso']):30.30} "
          f"{mapper.reg.shown(f['title'])[:32]}")
hand = sum(1 for f in findings if f["how"] == "hand")
many = sum(1 for f in findings if len(f["iso"]) >= 5)
print(f"{len(todo)} to review; {hand} mapped by hand; "
      f"{many} findings with five or more controls")
