#!/usr/bin/env python3
"""tabletop.py: read the tabletop exercise aloud, one step at a time.
  tabletop.py rules    the four rules, for the beginning
  tabletop.py N        inject number N with its questions
  tabletop.py N good   also what a good answer looks like (facilitator)
  tabletop.py sheet    an empty sheet for the observer"""
import sys
import textwrap

import yaml

t = yaml.safe_load(open(sys.path[0] + "/tabletop/injects.yaml"))
what = sys.argv[1] if len(sys.argv) > 1 else ""
fold = lambda s, pad="": textwrap.fill(s, 68, initial_indent=pad,
                                       subsequent_indent=pad)
if what == "rules":
    print(t["title"])
    for r in t["rules"]:
        print(fold("- " + r))
elif what == "sheet":
    print("No  Time            Who answered?  Known / unsure / unknown")
    for i, x in enumerate(t["injects"], 1):
        print(f"{i:<4}{x['at']:<16}{'_' * 13}  {'_' * 24}")
elif what.isdigit() and 0 < int(what) <= len(t["injects"]):
    x = t["injects"][int(what) - 1]
    print(f"Inject {what} of {len(t['injects'])}, {x['at']}")
    print(fold(x["text"]))
    for q in x["ask"]:
        print(fold("? " + " ".join(q.split())))
    if sys.argv[2:] == ["good"]:
        print(fold("Good: " + x["good"]))
else:
    print(__doc__)
