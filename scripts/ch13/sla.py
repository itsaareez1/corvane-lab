#!/usr/bin/env python3
"""Check Corvane's findings register against its remediation SLAs.
Chapter 13.

  ./sla.py register.csv --today 2027-03-01

The SLA clock starts on the day a finding is reported to its owner.
A finding on CISA's KEV list (kev = yes) gets 7 days, whatever its
priority: every finding in this register is on an internet-facing or
DMZ system. A finding with an approved exception is judged against
the exception's end date instead.
"""
import argparse
import csv
from datetime import date, timedelta

SLA_DAYS = {"P1": 14, "P2": 30, "P3": 90, "P4": 180}
KEV_DAYS = 7


def d(text):
    return date.fromisoformat(text) if text else None


def deadline(row):
    days = KEV_DAYS if row["kev"] == "yes" else SLA_DAYS[row["priority"]]
    return d(row["reported"]) + timedelta(days=days)


def judge(row, today):
    reported = d(row["reported"])
    due = deadline(row)
    closed = d(row["closed"])
    if closed:
        took = (closed - reported).days
        late = (closed - due).days
        result = f"met ({took} d)" if late <= 0 else f"MISSED by {late} d"
    elif row["exception_until"]:
        until = d(row["exception_until"])
        result = f"exception to {until:%d %b}"
        if until < today:
            result = "EXCEPTION EXPIRED"
    elif due < today:
        result = f"OVERDUE {(today - due).days} d"
    else:
        result = f"due in {(due - today).days} d"
    return due, result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("register")
    ap.add_argument("--today", type=date.fromisoformat,
                    default=date.today())
    a = ap.parse_args()
    print(f"{'ID':<4} {'P':<2} {'reported':<10} {'due':<10} "
          f"{'status':<9} result")
    for row in csv.DictReader(open(a.register)):
        due, result = judge(row, a.today)
        print(f"{row['id']:<4} {row['priority'][1]:<2} {row['reported']:<10} "
              f"{due.isoformat():<10} {row['status']:<9} {result}")


if __name__ == "__main__":
    main()
