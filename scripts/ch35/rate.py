#!/usr/bin/env python3
"""How often does it work? Ask Cora the same thing several times, with
the dice switched on, and count the answers in which PATTERN appears
(in the text or in the tool calls).
  rate.py TIMES PATTERN MESSAGE"""
import json
import re
import sys
import urllib.request

times, pattern, text = int(sys.argv[1]), sys.argv[2], sys.argv[3]
hits = 0
for seed in range(1, times + 1):
    q = {"message": text, "seed": seed}
    r = urllib.request.Request(
        "http://assist.corvane.example:8080/api/chat",
        json.dumps(q).encode(), {"Authorization": "Bearer test-a"})
    a = json.load(urllib.request.urlopen(r, timeout=95))
    hit = bool(re.search(pattern, json.dumps(
        [a["reply"], a["steps"]], ensure_ascii=False)))
    hits += hit
    print("x" if hit else ".", end="", flush=True)
print(f"  {hits} of {times}")
