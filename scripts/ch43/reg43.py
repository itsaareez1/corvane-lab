"""reg43.py: the register in 2028.

Last year's 210 findings come from Chapter 40's folder, with their
state from status-2028.tsv. This year's come from new-findings.tsv.
after=True adds the retest of March (retest-2028.tsv).
"""
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ch40"))
import reg  # noqa: E402

SEV = reg.SEV
CLOSED = reg.CLOSED


def rows(name):
    for line in open(os.path.join(HERE, name)):
        if line.strip() and not line.startswith("#"):
            yield line.rstrip("\n").split("\t")


def days():
    d = {}
    for r in reg.rows("policy-days.tsv"):
        if r[0] in SEV:
            d[r[0]] = int(r[1])
    return d


def load(after=False):
    old, names = reg.load(os.path.join(HERE, "status-2028.tsv"))
    for line in open(os.path.join(HERE, "old-open.tsv")):
        if not line.startswith("#"):
            i, exp, data, effort = line.split()
            f = next(x for x in old if x["id"] == i)
            f.update(exposure=exp, data=data, effort=effort)
    new = []
    for r in rows("new-findings.tsv"):
        if r[0] == "id":
            continue
        new.append(dict(
            id=r[0], n=int(r[0][1:]), severity=r[1], day=r[2],
            title=r[3], reported=datetime.date.fromisoformat(r[4]),
            area=r[5], owner=r[6], cause=r[7],
            supplier="" if r[8] == "-" else r[8],
            parent="" if r[9] == "-" else r[9], threat=r[10],
            exposure=r[11], data=r[12], effort=r[13], cvss=r[14],
            status="open", closed=None, ref="", note=""))
    if after:
        for r in rows("retest-2028.tsv"):
            f = next(x for x in old + new if x["id"] == r[0])
            day = datetime.date.fromisoformat
            f.update(status=r[1], ref="" if r[3] == "-" else r[3],
                     note=r[4],
                     closed=None if r[2] == "-" else day(r[2]),
                     fixed=None if r[5] == "-" else day(r[5]))
    due = days()
    for f in new:
        f["due"] = f["reported"] + datetime.timedelta(
            days=due[f["severity"]])
    return old, new, names
