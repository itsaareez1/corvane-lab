#!/usr/bin/env python3
"""plancheck.py FILE [--from DAY]: is this a plan, or a wish list?

Checks a development plan in the form of plan-template.md: a role,
hours and money at the top; three to five goals; for each goal a
reason, a measure somebody else could check, a date within eighteen
months, a first step, hours and cost; hours that fit the weeks; and
at least one goal that leaves something others can see.
"""
import datetime
import re
import sys

args = sys.argv[1:]
start = datetime.date.today()
if "--from" in args:
    start = datetime.date.fromisoformat(args[args.index("--from") + 1])
text = open(args[0]).read()
bad = []


def top(label):
    m = re.search(rf"(?m)^{label}:[ \t]*(.*)$", text)
    return m.group(1).strip() if m else ""


def number(s):
    m = re.search(r"\d+", s.replace(",", ""))
    return int(m.group()) if m else None


role, week, money = (top("Role in two years"),
                     number(top("Hours a week I can give")),
                     number(top("Money I can spend this year")))
if not role:
    bad.append("no role: a plan needs somewhere to go")
if week is None:
    bad.append("no hours a week")
if money is None:
    bad.append("no money for the year (0 is an answer)")
goals = re.split(r"(?m)^## Goal \d+:", text)[1:]
if not 3 <= len(goals) <= 5:
    bad.append(f"{len(goals)} goals; three to five is a plan")
hours = cost = public = 0
last = start
VAGUE = re.compile(r"(?i)\b(better|more|improve|learn about|"
                   r"get good|understand)\b")
for i, g in enumerate(goals, 1):
    f = dict(re.findall(r"(?m)^- ([A-Za-z ]+):[ \t]*(.*)$", g))
    for k in ("Why", "Measure", "By", "First step this week",
              "Hours", "Cost"):
        if not f.get(k, "").strip():
            bad.append(f"goal {i}: no '{k}'")
    m = f.get("Measure", "")
    if m and VAGUE.search(m) and not re.search(r"\d", m):
        bad.append(f"goal {i}: the measure can't be checked: "
                   f"'{m[:40]}'")
    try:
        by = datetime.date.fromisoformat(f.get("By", "").strip())
        if not start < by <= start + datetime.timedelta(days=548):
            bad.append(f"goal {i}: the date {by} is not within "
                       "eighteen months")
        last = max(last, by)
    except ValueError:
        if f.get("By", "").strip():
            bad.append(f"goal {i}: 'By' is not a date (YYYY-MM-DD)")
    hours += number(f.get("Hours", "")) or 0
    cost += number(f.get("Cost", "")) or 0
    if f.get("Shows in public as", "").strip().lower() not in (
            "", "-", "nothing", "none"):
        public += 1
weeks = max(1, (last - start).days // 7)
print(f"{len(goals)} goals, {hours} hours, {cost} in money, "
      f"to {last}")
if week is not None:
    have = weeks * week
    print(f"{weeks} weeks at {week} hours: {have} hours to spend")
    if hours > have:
        bad.append(f"the goals need {hours} hours, and you have {have}")
if money is not None and cost > money:
    bad.append(f"the goals cost {cost}, and you have {money}")
if goals and not public:
    bad.append("no goal leaves anything that others can see")
for b in bad:
    print(b)
print("A plan." if not bad else f"{len(bad)} to fix.")
sys.exit(1 if bad else 0)
