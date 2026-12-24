# Range Challenge 13: Quarter-End Numbers

**Chapter:** 13, Security Scanning and Vulnerability Management
**Difficulty:** Intermediate
**Needs:** Kali (or any computer with Python 3). No network access
and no scanning: this challenge is about the numbers.

## The brief

Marta's team has kept a findings register since October. Helen, the
CFO, wants one number for the board: how many findings missed their
remediation deadline in the last quarter of 2026. Marta's spreadsheet
says none. Copy the register to Kali first:

```bash
host$ docker cp ../challenges/challenge-13/register-q4-2026.csv \
    kali:/root/ch13/
```

> I counted every finding with a closed date before its deadline as
> met. I think we're at 100%. Could you check it against the policy
> before it goes to Helen? — Marta

Apply Corvane's remediation policy, below, to every row as of
**31 December 2026**, and find each finding that missed its deadline.

## Corvane's remediation policy (version 1.0, October 2026)

1. **Deadlines.** A finding must be fixed within 14 days (P1), 30
   days (P2), 90 days (P3) or 180 days (P4) of the day it was
   reported. Day 0 is the reported date.
2. **Known exploited.** A finding on CISA's KEV catalog on an
   internet-facing system must be fixed within 7 days, whatever its
   priority.
3. **Fixed means retested.** A finding counts as fixed on the date a
   retest confirmed the fix (`pass`), not the date the owner closed
   it. A failed retest means it's still open.
4. **Exceptions.** An approved exception moves the deadline to the
   exception's end date, but only if it was approved on or before the
   original deadline. An exception approved later doesn't undo a
   missed deadline.
5. **Missed** means fixed after the deadline, or still open on
   31 December 2026 with the deadline already past.

## The flag

The IDs of the findings that missed their deadline, in register
order, joined by hyphens:

    CORVANE{V01-V02-V03}

That example is wrong. Check yours from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 13 'CORVANE{...}'
```

## Then write it up

Write two sentences for Helen: the real SLA compliance for the
quarter, as "N of M findings due by 31 December met their deadline",
and the one change to Marta's process that would have caught the
difference. Count a finding as due if its deadline fell on or before
31 December, or if it was fixed by then.

## Rules

- Use the policy as written, even where you'd write it differently.
  Note any rule you'd change in your write-up instead.
- `sla.py` from the chapter is a good start, but it doesn't know rules
  2 to 4 as they're written here. Extend a copy, or work by hand.
