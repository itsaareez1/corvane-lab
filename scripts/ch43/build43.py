#!/usr/bin/env python3
"""build43.py report|deck|letter|all: build the capstone's documents.

Words come from CORV-2028-01/report/. Every number comes from the
register at the moment of the build. The result goes to
CORV-2028-01/out/. Nothing is written if a line of never-print.txt
is found in the text. "letter" and "deck" count with the retest.
"""
import os
import sys

import yaml

import reg43

HERE = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HERE, "CORV-2028-01")
R = os.path.join(E, "report")
meta = yaml.safe_load(open(os.path.join(R, "meta.yaml")))
RETURNS = "F211 F212 F214 F215 F216 F217 F218 F219".split()


def numbers(after):
    old, new, names = reg43.load(after)
    closed = reg43.CLOSED
    n = dict(
        old=len(old), new=len(new),
        old_closed=sum(f["status"] in closed for f in old),
        old_acc=sum(f["status"] == "accepted" for f in old),
        old_crit=sum(f["severity"] == "Critical" for f in old),
        new_high=sum(f["severity"] == "High" for f in new),
        new_closed=sum(f["status"] in closed for f in new),
        ret=sum(f["id"] in RETURNS for f in new),
        par=sum(bool(f["parent"]) for f in new))
    n["old_rest"] = n["old"] - n["old_closed"] - n["old_acc"]
    return old, new, names, n


def short(t, k=66):
    return t if len(t) <= k else t[:k].rsplit(" ", 1)[0] + " ..."


def table(fs):
    out = ["| No. | Rating | Finding | Owner | State |",
           "|---|---|---|---|---|"]
    for f in fs:
        out.append(f"| {f['id']} | {f['severity']} | "
                   f"{short(reg43.reg.shown(f['title']))} | "
                   f"{f['owner']} | {f['status']} |")
    return "\n".join(out)


def writeups(new):
    out, missing = [], []
    for f in new:
        path = os.path.join(R, "findings", f["id"] + ".yaml")
        if not os.path.exists(path):
            missing.append(f["id"])
            continue
        w = yaml.safe_load(open(path))
        out.append(f"### {w['id']}: {w['title']}\n")
        line = f"**Rating:** {w['severity']}."
        if w.get("cvss"):
            line += f" CVSS 3.1: {w['score']} (`{w['cvss']}`)."
        out.append(line + f" **Where:** {w['where']}. "
                   f"**Found:** {w['found']}.\n")
        if w.get("severity-reason"):
            out.append(w["severity-reason"] + "\n")
        for k, head in (("summary", "What we found"),
                        ("impact", "What it means"),
                        ("fix", "What to do"), ("retest", "Retest")):
            if w.get(k):
                out.append(f"**{head}.** {w[k]}\n")
        out.append(f"**Evidence:** `{w['evidence']}`\n")
    return "\n".join(out), missing


def report():
    old, new, names, n = numbers(False)
    body, missing = writeups(new)
    rest = [f for f in old if f["status"] not in reg43.CLOSED]
    summary = open(os.path.join(R, "summary.md")).read().format(**n)
    t = [f"# {meta['title']}\n",
         f"{meta['client']}, {meta['engagement']}. Version "
         f"{meta['version']}, {meta['date']}. {meta['class']}\n",
         "## 1. Summary\n", summary,
         "## 2. One year on\n",
         "| | 2027 | 2028 |\n|---|---|---|",
         f"| Findings made | {n['old']} | {n['new']} |"]
    for s in reg43.SEV:
        t.append(f"| {s} | {sum(f['severity'] == s for f in old)} | "
                 f"{sum(f['severity'] == s for f in new)} |")
    t += [f"\nOf the {n['old']} findings of 2027, {n['old_closed']} "
          f"are closed, {n['old_acc']} are accepted until a date, and "
          f"{n['old_rest']} are open or partly fixed.\n",
          "## 3. Findings of 2028\n", table(new), "", body,
          "## 4. Findings of 2027 that aren't closed\n", table(rest),
          ""]
    if missing:
        t.append("*Write-ups still missing: " + ", ".join(missing)
                 + ".*\n")
    return "\n".join(t), missing


def deck():
    old, new, names, n = numbers(True)
    left = [f for f in new if f["status"] not in reg43.CLOSED]
    s = [
        ("Security testing 2028: one year on",
         [meta["client"] + ", board meeting of 30 March 2028",
          "Tested 7 to 18 February; retested 20 and 21 March"]),
        ("The short answer",
         ["What you fixed has stayed fixed",
          "What you built new has last year's faults",
          "One decision of last August would have caught most of it"]),
        ("Last year's findings",
         [f"{n['old_closed']} of {n['old']} closed, each one checked "
          "by us",
          f"{n['old_acc']} accepted by you until a date",
          f"{n['old_rest']} still open or partly fixed"]),
        ("This year's findings",
         [f"{n['new']} new; last year {n['old']}",
          f"None critical; last year {n['old_crit']}",
          f"{n['new_high']} high",
          "Your monitoring noticed us in eleven minutes"]),
        ("Where they came from",
         [f"{n['ret']} of {n['new']}, and all {n['new_high']} high "
          "ones: the returns project",
          "Six weeks of building, live on 15 November",
          f"{n['par']} repeat a kind of fault that was fixed "
          "elsewhere last year",
          "One closed finding of 2027 came back with it"]),
        ("14 February",
         ["6,412 return labels were readable by anybody, for three "
          "months",
          "Closed 32 minutes after our call",
          "Nobody can show whether they were read",
          "What to report, and to whom, is with your lawyer"]),
        ("Why it happened",
         ["12 August 2027: you decided that no supplier's system "
          "goes live without a security check",
          "Returns went live without one",
          "The decision has no owner and no place in a project's "
          "plan"]),
        ("Three decisions for today",
         ["An owner for the August decision, and a gate no project "
          "passes without a review",
          "An owner for the asset inventory, checked against a scan "
          "each quarter",
          "One button to report a message; practice for the "
          "warehouse offices"]),
        ("Where things stand",
         [f"{n['new_closed']} of {n['new']} new findings closed and "
          "retested",
          f"{len(left)} not closed: the kiosk, one cloud role, "
          "staff reporting, the inventory",
          "One is past your own deadline: the supplier's kiosk",
          "Next: retest of the rest in June; yearly test in "
          "February 2029"]),
    ]
    out = [f"# {s[0][0]}\n"] + [f"- {x}" for x in s[0][1]]
    for title, lines in s[1:]:
        out += ["\n---\n", f"## {title}\n"] + [f"- {x}" for x in lines]
    return "\n".join(out) + "\n", []


def letter():
    old, new, names, n = numbers(True)
    left = len(new) - n["new_closed"]
    t = f"""{meta['firm']}

22 March 2028

**To whom it may concern**

**Security testing of {meta['client']} in 2028, and retest**

{meta['client']} ("Corvane") has asked us to confirm the following,
and has agreed that this letter is shown to its customers.

1. From 7 to 18 February 2028 we carried out security tests for
   Corvane under the engagement {meta['engagement']}, a year after
   our first tests. They covered the servers that face the
   internet, the customer portal with its shop and Partner API,
   the network, servers and directory of Warehouse 1, the cloud
   accounts, e-mail and one exercise with staff.
2. We reported {n['new']} new findings. None was rated critical.
3. On 20 and 21 March 2028 we tested again. {n['new_closed']} of the
   {n['new']} findings were closed, and we checked each fix
   ourselves. For the other {left}, Corvane has named owners and
   dates.
4. Of the {n['old']} findings of our tests in 2027,
   {n['old_closed']} are closed and checked. {n['old_acc']} are
   accepted by Corvane's management until a date, and
   {n['old_rest']} are open or partly fixed.

This letter does not list findings, and it is not a certificate. A
test covers what was in scope during the days of the test, and no
test can show that a system has no flaws. Questions about details
should go to Corvane, which decides what it shares.

{meta['lead']}
"""
    return t, []


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    jobs = dict(report=report, deck=deck, letter=letter)
    secrets = [x.strip()
               for p in (HERE, os.path.join(HERE, "..", "ch40"))
               for x in open(os.path.join(p, "never-print.txt"))
               if x.strip() and not x.startswith("#")]
    os.makedirs(os.path.join(E, "out"), exist_ok=True)
    for name in jobs if what == "all" else [what]:
        text, missing = jobs[name]()
        if any(s in text for s in secrets):
            sys.exit(f"{name}: a secret is in the text; nothing "
                     "written")
        open(os.path.join(E, "out", name + ".md"), "w").write(text)
        note = f"; {len(missing)} write-ups missing" if missing else ""
        print(f"out/{name}.md: {len(text.split())} words{note}")


main()
