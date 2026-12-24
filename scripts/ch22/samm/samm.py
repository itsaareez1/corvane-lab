"""samm.py: scores an OWASP SAMM 2.0 assessment (Chapter 22).

    python3 samm.py answers.csv [targets.csv]

Each answer counts no = 0, some = 0.25, half = 0.5, most = 1. A
stream's score is the sum of its three levels' answers, so 0 to 3; a
practice's score is the average of its two streams; a business
function's score is the average of its three practices.
"""
import csv
import sys
from collections import OrderedDict

POINTS = {"no": 0, "some": 0.25, "half": 0.5, "most": 1}
streams = OrderedDict()
for r in csv.DictReader(open(sys.argv[1])):
    key = (r["function"], r["practice"], r["stream"])
    streams[key] = streams.get(key, 0) + POINTS[r["answer"]]
targets = {}
if len(sys.argv) > 2:
    targets = {r["practice"]: float(r["target"])
               for r in csv.DictReader(open(sys.argv[2]))}
practices = OrderedDict()
for (fn, pr, st), score in streams.items():
    practices.setdefault((fn, pr), {})[st] = score
print(f"{'function':15}{'practice':28}{'A':>5}{'B':>5}{'score':>7}"
      f"{'target':>8}")
by_fn = OrderedDict()
for (fn, pr), s in practices.items():
    score = (s["A"] + s["B"]) / 2
    by_fn.setdefault(fn, []).append(score)
    t = f"{targets[pr]:8.2f}" if pr in targets else ""
    print(f"{fn:15}{pr:28}{s['A']:5.2f}{s['B']:5.2f}{score:7.2f}{t}")
print()
for fn, scores in by_fn.items():
    print(f"{fn:15}{sum(scores) / len(scores):5.2f}")
allp = [x for v in by_fn.values() for x in v]
print(f"{'overall':15}{sum(allp) / len(allp):5.2f}")
