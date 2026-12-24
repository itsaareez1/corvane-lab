#!/usr/bin/env python3
"""Write pilot-plan.csv: what each made-up mailbox owner will do.
Minutes after delivery; empty means never. The numbers are invented
so that there is something to measure."""
import csv
import random

random.seed(27)
TEAMS = ["Dispatch", "Warehouse 1", "Customer Support", "Finance", "Sales"]
CLICK = {3: 7, 6: 22, 12: 10, 18: 29, 21: 14, 30: 36, 38: 18}
REPORT = {5: 12, 7: 24, 9: 33, 14: 16, 18: 31, 20: 9, 22: 18, 25: 40,
          27: 13, 29: 27, 33: 20, 35: 11, 40: 45, 21: 17}
with open("pilot-plan.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["mailbox", "team", "open", "click", "report"])
    for i in range(1, 41):
        c, r = CLICK.get(i), REPORT.get(i)
        first = min([x for x in (c, r) if x] or [0])
        o = first - 1 if first else (random.randint(8, 44)
                                     if random.random() < 0.45 else "")
        w.writerow([f"pilot{i:02}", TEAMS[(i - 1) // 8], o,
                    c or "", r or ""])
