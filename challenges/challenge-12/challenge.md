# Range Challenge 12: The Auditor's Report

**Chapter:** 12, Service Identification and Vulnerability Assessment
**Difficulty:** Intermediate
**Needs:** Kali and the Corvane lab as set up in Chapter 12, with
ftp01 running. Work only from 10.10.20.99 and send packets only to
addresses in `targets.txt`. No scanner is needed.

## The brief

Daniel has found the findings list from the audit Corvane paid for in
2025. Copy it to Kali first:

```bash
host$ docker cp ../challenges/challenge-12/auditor-2025.csv \
    kali:/root/ch12/
```

> Last year's auditor gave us eight findings, and we never fixed any
> of them, because nobody believed them. Before your report goes to
> the board, I want to know which of these are real today and which
> never were. Please don't just rerun their scanner. Check each one.

For each of the eight findings in `auditor-2025.csv`, decide whether
it's true today on the lab, with the least intrusive check that proves
it either way. Some are real. Some are false positives.

## The flag

The IDs of the false positives, in order, joined by hyphens:

    CORVANE{A1-A2-A3}

That example is wrong. Check yours from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 12 'CORVANE{...}'
```

## Then write it up

Add a row for each auditor finding to your validated findings table:
the check you ran, what it showed, and your verdict (confirmed, false
positive, or unable to verify). For each false positive, write one
sentence on what probably fooled the auditor's scanner.

## Rules

- Prove, don't exploit. Read a harmless file, list a share, ask a
  question. Don't log in with guessed passwords, don't write to
  anything, and don't send SNMP set requests.
- The only credential you may use is the svc-scan key, and only on
  ftp01.
