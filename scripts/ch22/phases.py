"""phases.py: counts findings by the stage of building software that
would have caught each one first and most cheaply (Chapter 22).

    python3 phases.py findings.csv
"""
import csv
import sys
from collections import Counter

STAGES = ["requirements", "design", "code", "build", "operations"]
SEV = ["Critical", "High", "Medium", "Low"]
rows = list(csv.DictReader(open(sys.argv[1])))
n = Counter((r["stage"], r["severity"]) for r in rows)
print(f"{'stage':13}" + "".join(f"{s:>9}" for s in SEV) + f"{'total':>7}")
for st in STAGES:
    t = sum(n[st, s] for s in SEV)
    print(f"{st:13}" + "".join(f"{n[st, s]:9}" for s in SEV) +
          f"{t:7}  {t / len(rows):4.0%}")
print(f"{'all':13}" + "".join(
    f"{sum(n[st, s] for st in STAGES):9}" for s in SEV) + f"{len(rows):7}")
