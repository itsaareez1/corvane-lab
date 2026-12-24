# Range Challenge 15: Coverage Claims

**Chapter:** 15, Web Application Penetration Testing Methodology
**Difficulty:** Beginner
**Needs:** any computer with a spreadsheet program, or Python 3. No
network access and no testing: this challenge is about reading a
coverage claim against its evidence.

## The brief

Before your firm, another firm tested the portal's previous version,
2.13, for one day in November 2026. Its report said "no access
control issues." You know better now. Priya has sent you two files
from that test:

- `checklist-2026-11.md`, the firm's coverage checklist.
- `proxy-history-2026-11.csv`, the tester's complete proxy history
  for the day, exported from their proxy. Passwords in request
  bodies were masked before it was sent to Corvane.

> Their checklist says everything was done. How much of it can I
> believe? I'd like to know before I tell the board that the portal
> had a clean test last year. — Priya

These files are made up for the book. Portal 2.13 had an Export
button on the shipments page, which is why the tester's history uses
`/api/export`.

## What you know

1. The `session` column shows the first four characters of the
   `portal_session` cookie each request carried; `-` means none. The
   tester's notes say `7Gq2` and `Rt4m` were Alice's sessions, and
   `Kp9w` was Adam's.
2. Everything the tester sent went through the proxy. If a request
   isn't in the history, it wasn't sent.
3. The export has one row per request. The proxy kept every full
   request and response, headers included, and Priya can send any of
   them; you don't need them to answer.
4. Portal 2.13 had the same endpoints as 2.14, listed in Table 15-1,
   except that the Export button still used `/api/export`.

## Your task

For each row the checklist marks **Done**, decide whether the history
contains the requests that test would need. A row is supported only
if the history shows the whole test, as the row describes it: not
part of it, and not the same test with fewer roles or endpoints.

## Flag

The IDs of the Done rows the history doesn't support, in checklist
order, joined by hyphens: `CORVANE{X1-Y2}` (that example is wrong,
and the number of IDs in it isn't a hint). Check it with:

```bash
host$ python3 ../tools/check_flag.py 15 'CORVANE{...}'
```

Then write a short paragraph for Priya: what the previous test can
be relied on for, what it can't, and why "no access control issues"
was not a claim it could make.
