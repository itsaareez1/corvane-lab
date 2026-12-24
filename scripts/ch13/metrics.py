#!/usr/bin/env python3
"""Vulnerability management metrics from Corvane's findings register.
Chapter 13.

  ./metrics.py register.csv --today 2027-03-01
  ./metrics.py register.csv --today 2027-03-01 --daily > open-by-day.csv

The second form prints how many findings of each priority were open
on each day, for a chart.
"""
import argparse
import csv
from datetime import date, timedelta
from statistics import mean

from sla import SLA_DAYS, d, deadline

PRIOS = ["P1", "P2", "P3", "P4"]


def is_open(row, day):
    closed = d(row["closed"])
    return d(row["reported"]) <= day and (closed is None or closed > day)


def summary(rows, today):
    def count(test):
        return [sum(1 for r in rows if r["priority"] == p and test(r))
                for p in PRIOS]

    def line(label, nums):
        cells = "".join(f"{n:>5}" for n in nums)
        print(f"{label:<24}{cells}{sum(nums):>6}")

    print(f"{'As of ' + today.isoformat():<24}"
          + "".join(f"{p:>5}" for p in PRIOS) + f"{'all':>6}")
    line("Reported", count(lambda r: True))
    line("Closed", count(lambda r: r["closed"]))
    line("Open", count(lambda r: is_open(r, today)))
    line("  with an exception", count(lambda r: is_open(r, today)
                                      and r["exception_until"]))
    overdue = [r["id"] for r in rows if is_open(r, today)
               and not r["exception_until"]
               and deadline(r) < today]
    closed = [r for r in rows if r["closed"]]
    met = [r for r in closed if d(r["closed"]) <= deadline(r)]
    print(f"Closed within SLA: {len(met)} of {len(closed)} "
          f"({round(100 * len(met) / len(closed))}%)")
    for p in PRIOS:
        days = [(d(r["closed"]) - d(r["reported"])).days
                for r in closed if r["priority"] == p]
        if days:
            avg = int(mean(days) * 10 + 0.5) / 10    # round half up
            print(f"Mean days to close, {p}: {avg} "
                  f"(SLA {SLA_DAYS[p]})")
    print("Overdue:", ", ".join(overdue) or "none")
    oldest = max((r for r in rows if is_open(r, today)),
                 key=lambda r: (today - d(r["reported"])).days)
    print(f"Oldest open: {oldest['id']}, "
          f"{(today - d(oldest['reported'])).days} days")


def daily(rows, today):
    day = min(d(r["reported"]) for r in rows)
    print("date," + ",".join(PRIOS))
    while day <= today:
        print(day.isoformat() + "," + ",".join(
            str(sum(1 for r in rows if r["priority"] == p
                    and is_open(r, day))) for p in PRIOS))
        day += timedelta(days=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("register")
    ap.add_argument("--today", type=date.fromisoformat,
                    default=date.today())
    ap.add_argument("--daily", action="store_true")
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.register)))
    (daily if a.daily else summary)(rows, a.today)


if __name__ == "__main__":
    main()
