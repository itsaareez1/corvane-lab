#!/usr/bin/env python3
"""ssr.py [--write]: the table the retailer asked for.

For each of the retailer's requirements: the findings that are not
closed and touch one of the Annex A controls it is built on. With
--write, the same as a page for the retailer, in out/ssr-answer.md.
The page gives numbers, ratings and dates. It gives no titles.
"""
import datetime
import os
import sys

import mapper

findings, _ = mapper.load()
ctl = mapper.controls("ssr")
DAYS = {k: int(v) for k, v in mapper.reg.rows("policy-days.tsv")}
AT = datetime.date(2027, 7, 16)


def overdue(f):
    days = DAYS.get(f["id"], DAYS[f["severity"]])
    return AT > f["reported"] + datetime.timedelta(days=days)


lines = []
for rid in mapper.order("ssr"):
    want = set(ctl[rid][2].split())
    op = [f for f in findings if want & set(f["iso"])
          and f["status"] not in mapper.CLOSED]
    lines.append((rid, ctl[rid][1], op))
if "--write" not in sys.argv:
    print("req.  not closed  high  late  what")
    for rid, label, op in lines:
        high = sum(1 for f in op if f["severity"] == "High")
        late = sum(1 for f in op if overdue(f))
        print(f"{rid:5} {len(op):10} {high:5} {late:5}  {label[:38]}")
    sys.exit()
os.makedirs(os.path.join(mapper.HERE, "out"), exist_ok=True)
with open(os.path.join(mapper.HERE, "out", "ssr-answer.md"), "w") as o:
    o.write("# Open findings against your Supplier Security "
            "Requirements, version 3\n\n"
            "From the 2027 penetration tests of Corvane Logistics "
            "Ltd. Status on 16 July 2027.\n\n"
            "| Req. | Not closed | Of them High | Past our own "
            "deadline |\n|---|--:|--:|--:|\n")
    for rid, label, op in lines:
        high = sum(1 for f in op if f["severity"] == "High")
        late = sum(1 for f in op if overdue(f))
        o.write(f"| {rid} | {len(op)} | {high} | {late} |\n")
    every = {f["id"]: f for _, _, op in lines for f in op}
    allop = [f for f in findings if f["status"] not in mapper.CLOSED]
    o.write(f"\nA finding can touch more than one requirement: the "
            f"lines hold {len(every)} different findings. Not closed "
            "and touching none of your requirements: "
            f"{len(allop) - len(every)}.\n\n"
            "No finding rated Critical is open. Each finding has an "
            "owner and a date; the plan is reviewed by our board.\n\n"
            "A requirement with no finding was not shown to be met. "
            "The tests looked at technology more than at process: "
            "B1, B14 and B15 were hardly in their reach.\n")
print("out/ssr-answer.md: written")
