#!/usr/bin/env python3
"""exercise.py FILE: count a staff exercise, in all and by department.

The file has no names, and this tool adds none. The number to watch
is the last one: who reported.
"""
import csv
import sys

rows = [r for r in csv.reader(open(sys.argv[1]))
        if r and not r[0].startswith("#")]
head = "sent opened clicked entered reported".split()


def line(name, rs):
    n = [len(rs)] + [sum(int(r[i]) for r in rs) for i in (2, 3, 4, 5)]
    return f"{name:20}" + "".join(f"{x:>9}" for x in n)


print(" " * 20 + "".join(f"{h:>9}" for h in head))
for d in sorted({r[1] for r in rows}):
    print(line(d, [r for r in rows if r[1] == d]))
print(line("All", rows))
