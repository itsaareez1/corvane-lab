#!/usr/bin/env python3
"""build.py [summary|report|board|letter|all]: build the documents.

The words come from the templates in report/. Every number, table and
finding comes from the register and the files in report/findings/, at
the moment of the build. Nothing is typed twice. The result goes to
out/. Before anything is written, the text is searched for the
secrets in never-print.txt; if one is found, nothing is written.
"""
import datetime
import glob
import os
import re
import sys

import jinja2
import yaml

import reg

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
findings, cause_names = reg.load()
by_id = {f["id"]: f for f in findings}
meta = yaml.safe_load(open("report/meta.yaml"))
AT = reg.day(meta["status-day"])
DAYS = {k: int(v) for k, v in reg.rows("policy-days.tsv")}
titles = dict(reg.rows("report/titles.tsv"))


def short(f):
    if f["id"] in titles:
        return titles[f["id"]]
    t = f["title"]
    m = re.match(r"^(.{25,78}?)(?:: |\. |; | \()", t + ". ")
    s = m.group(1) if m else t
    if len(s) > 78:
        s = s[:78].rsplit(" ", 1)[0] + " …"
    return s


def overdue(f):
    days = DAYS.get(f["id"], DAYS[f["severity"]])
    due = f["reported"] + datetime.timedelta(days=days)
    return f["status"] not in reg.CLOSED + ("accepted",) and AT > due


def count(test):
    return sum(1 for f in findings if test(f))


def table(by, only=None):
    """A Markdown table: one row per value of BY, one column a rating."""
    fs = [f for f in findings if not only or only(f)]

    def key(f):
        if by == "cause":
            return cause_names[f["cause"]]
        if by == "supplier":
            return f["supplier"] or "Corvane's own systems"
        return f[by]
    order = []
    for f in fs:
        if key(f) not in order:
            order.append(key(f))
    if by == "status":
        order = [s for s in reg.STATES if s in order]
    if by in ("cause", "supplier"):
        order.sort(key=lambda k: -sum(1 for f in fs if key(f) == k))
    out = [f"| {by.capitalize()} | Critical | High | Medium | Low | All |",
           "|---|--:|--:|--:|--:|--:|"]
    total = [0] * 4
    for k in order:
        line = [sum(1 for f in fs if key(f) == k and f["severity"] == s)
                for s in reg.SEV]
        total = [a + b for a, b in zip(total, line)]
        out.append(f"| {k} | " + " | ".join(map(str, line))
                   + f" | {sum(line)} |")
    out.append("| **All** | " + " | ".join(f"**{n}**" for n in total)
               + f" | **{sum(total)}** |")
    return "\n".join(out)


def register():
    out = ["| No. | Rating | Status | Finding |", "|---|---|---|---|"]
    for f in findings:
        out.append(f"| {f['id']} | {f['severity']} | {f['status']} | "
                   f"{short(f)} |")
    return "\n".join(out)


def late_list():
    out = ["| No. | Rating | Due | Owner | Finding |", "|---|---|---|---|---|"]
    for f in findings:
        if overdue(f) and f["severity"] in ("Critical", "High"):
            days = DAYS.get(f["id"], DAYS[f["severity"]])
            due = f["reported"] + datetime.timedelta(days=days)
            out.append(f"| {f['id']} | {f['severity']} | "
                       f"{due.day} {due:%B} | {f['owner']} | {short(f)} |")
    return "\n".join(out)


def risks():
    def band(n):
        return ("low" if n <= 3 else "medium" if n <= 6
                else "high" if n <= 9 else "very high")
    out = ["| Risk | When found | Now | Findings closed |",
           "|---|---|---|---|"]
    for rid, name, l0, i0, l1, i1, nums in reg.rows("risks.tsv"):
        fs = [by_id["F" + n] for n in nums.split()]
        done = sum(1 for f in fs if f["status"] in reg.CLOSED)
        then, now = int(l0) * int(i0), int(l1) * int(i1)
        out.append(f"| {rid}. {name} | {band(then)} ({then}) | "
                   f"{band(now)} ({now}) | {done} of {len(fs)} |")
    return "\n".join(out)


def written():
    """The findings that have a file of their own, as Markdown."""
    out = []
    files = sorted(glob.glob("report/findings/F*.yaml"),
                   key=lambda p: int(re.search(r"F(\d+)", p).group(1)))
    for path in files:
        w = yaml.safe_load(open(path))
        r = by_id[w["id"]]
        out.append(f"### {w['id']}. {w['title']}\n")
        out.append("| | |\n|---|---|")
        rating = w["severity"]
        if w.get("cvss"):
            rating += f" (CVSS 3.1 base score {w['score']}, {w['cvss']})"
        out.append(f"| Rating | {rating} |")
        why = w.get("severity-reason") or w.get("cvss-reason")
        if why:
            out.append(f"| Why this rating | {why} |")
        out.append(f"| Where | {w['where']} |")
        out.append(f"| Found | {reg.day(str(w['found'])):%-d %B %Y} |")
        out.append(f"| Status on {AT:%-d %B} | {r['status']} |")
        out.append(f"| Owner | {r['owner']} |")
        out.append(f"| Cause | {cause_names[r['cause']]} |\n")
        out.append(f"**What we found.** {w['summary']}\n")
        out.append(f"**Why it matters.** {w['impact']}\n")
        out.append("**How to see it again.**\n")
        out += [f"{n}. {s}" for n, s in enumerate(w["steps"], 1)]
        out.append("\n**Evidence.** "
                   + ", ".join(f"`{e}`" for e in w["evidence"]) + "\n")
        out.append("**What to do.**\n")
        out.append("| Recommendation | Who | When |\n|---|---|---|")
        out += [f"| {x['what']} | {x['who']} | {x['when']} |"
                for x in w["fix"]]
        out.append(f"\n**Retest.** {w['retest']}\n")
        out.append("**References.** " + "; ".join(w["refs"]) + "\n")
    return "\n".join(out)


closed = count(lambda f: f["status"] in reg.CLOSED)
n = dict(
    all=len(findings), closed=closed,
    retested=count(lambda f: f["status"] == "retested"),
    fixed=count(lambda f: f["status"] == "fixed"),
    partly=count(lambda f: f["status"] == "partly"),
    open=count(lambda f: f["status"] == "open"),
    notclosed=len(findings) - closed,
    late=count(overdue),
    late_high=count(lambda f: overdue(f) and f["severity"] == "High"),
    late_crit=count(lambda f: overdue(f) and f["severity"] == "Critical"),
    crit=count(lambda f: f["severity"] == "Critical"),
    crit_closed=count(lambda f: f["severity"] == "Critical"
                      and f["status"] in reg.CLOSED),
    crit_seen=count(lambda f: f["severity"] == "Critical"
                    and f["status"] == "retested"),
    high=count(lambda f: f["severity"] == "High"),
    supplier=count(lambda f: f["supplier"]),
    pct_closed=round(100 * closed / len(findings)),
    pct_supplier=round(100 * count(lambda f: f["supplier"])
                       / len(findings)),
    to_retest=count(lambda f: f["status"] in ("fixed", "partly")),
)
env = jinja2.Environment(loader=jinja2.FileSystemLoader("report"),
                         undefined=jinja2.StrictUndefined,
                         keep_trailing_newline=True)
ctx = dict(n=n, meta=meta, table=table, register=register, risks=risks,
           written=written, late_list=late_list,
           not_closed=lambda f: f["status"] not in reg.CLOSED,
           manifest=open("evidence/MANIFEST.sha256").read().strip())
DOCS = {"summary": ("summary.md", "CORV-2027-01-summary.md"),
        "report": ("report.md", "CORV-2027-01-final-report.md"),
        "board": ("board.md", "CORV-2027-01-board-page.md"),
        "letter": ("letter.md", "CORV-2027-01-customer-letter.md")}
want = sys.argv[1] if len(sys.argv) > 1 else "all"
todo = DOCS if want == "all" else {want: DOCS[want]}
texts = {out: env.get_template(src).render(**ctx)
         for src, out in todo.values()}
secrets = [w.strip() for w in open("never-print.txt")
           if w.strip() and not w.startswith("#")]
hits = [(name, i, s) for name, text in texts.items()
        for i, line in enumerate(text.split("\n"), 1)
        for s in secrets if s in line]
if hits:
    for name, i, s in hits:
        print(f"REFUSED: {name} line {i} holds a secret "
              f"({s[:2]}{'*' * (len(s) - 2)})")
    print("nothing written")
    sys.exit(1)
os.makedirs("out", exist_ok=True)
for name, text in texts.items():
    open(os.path.join("out", name), "w").write(text)
    words = len(re.findall(r"[A-Za-z][A-Za-z'’-]*", text))
    print(f"out/{name}: {words} words")
