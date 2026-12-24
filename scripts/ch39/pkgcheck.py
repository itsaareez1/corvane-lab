#!/usr/bin/env python3
"""pkgcheck.py: is the engagement package for Halden Freight complete?

Run it in the folder HF-2027-01. It looks for the twelve files, reads
the ones a machine can read, and tries the traps of the brief. It
can't judge whether your rules are wise; a reviewer does that.
"""
import datetime as d
import ipaddress
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import window  # noqa: E402  (the same reader that window.py uses)

FILES = ["admin/engagement.txt", "admin/intake.md",
         "admin/authorization.md", "admin/roe.md", "admin/windows.txt",
         "admin/risks.tsv", "admin/contacts.md",
         "admin/evidence-plan.md", "admin/stop.md", "admin/qa-plan.md",
         "scope/scope.txt", "scope/exclude.txt"]
IN = ["10.70.20.20", "10.70.20.34", "198.51.100.66", "10.70.30.15"]
NOT_IN = ["198.51.100.140", "10.70.50.2", "192.0.2.200", "10.70.40.9"]
MOMENTS = [("internal", "2027-07-27T10:00+02:00", True),
           ("internal", "2027-07-27T14:30+02:00", False),
           ("internal", "2027-07-29T10:00+02:00", False),
           ("scanners", "2027-07-28T23:00+02:00", False)]
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print(("ok    " if ok else "FIX   ") + text)


def body(path):
    """The lines of a file that aren't comments or headings."""
    return [x.strip() for x in open(path)
            if x.strip() and not x.lstrip().startswith("#")]


def nets(path):
    out = []
    for line in open(path):
        net, _, why = line.partition("#")
        if net.strip():
            out.append((ipaddress.ip_network(net.strip(), strict=False),
                        why.strip()))
    return out


def allowed(addr, scope, excl):
    a = ipaddress.ip_address(addr)
    return any(a in n for n, _ in scope) and \
        not any(a in n for n, _ in excl)


missing = [f for f in FILES if not os.path.exists(f)]
say(not missing, "twelve files" + (": no " + ", ".join(missing)
                                   if missing else ""))
if missing:
    sys.exit("Make the missing files first.")

fact = dict(x.split(":", 1) for x in open(FILES[0]) if ":" in x)
fact = {k.strip(): v.strip() for k, v in fact.items()}
signer = fact.get("authorized", "")
say("Tangen" in signer and "Berge" not in signer,
    "the authorization is signed by somebody who can give it")
try:
    final = d.date.fromisoformat(fact["report-final"])
    gone = d.date.fromisoformat(fact["delete-after"])
    say(final < gone, f"a retention date ({(gone - final).days} days "
        "after the report)")
except (KeyError, ValueError):
    say(False, "report-final and delete-after as dates")
auth = open("admin/authorization.md").read()
say("Kystnett" in auth, "the hosting company is named in the letter")
say("Aasen" in auth or "Air Cargo" in auth,
    "the second company in the shared tenant is named in the letter")

scope, excl = nets(FILES[10]), nets(FILES[11])
for a in IN:
    say(allowed(a, scope, excl), f"{a} may be tested")
for a in NOT_IN:
    say(not allowed(a, scope, excl), f"{a} may not be tested")
say(excl and all(why for _, why in excl),
    "every exclusion has its reason")

window.FILE = FILES[4]
try:
    rows = list(window.lines())
    say(any(r[0] == "closed" for r in rows), "at least one blackout")
    for what, when, want in MOMENTS:
        t = window.stamp(when)
        got = window.decide(what, t)[0]
        say(got == want, f"{what} {t.strftime('%a %d %b %H:%M')} is "
            + ("open" if want else "closed"))
except SystemExit as e:
    say(False, f"the windows file can be read ({e})")

rules = [x for x in body(FILES[3])
         if re.match(r"\d+\. .+\| *check: *\S", x)]
say(len(rules) >= 8, f"{len(rules)} rules with a check (8 or more)")
risks = [x.split("\t") for x in body(FILES[5])]
good = [r for r in risks if len(r) == 6 and r[2] in "LMH"
        and r[3] in "LMH"]
say(len(good) >= 6 and len(good) == len(risks),
    f"{len(good)} of {len(risks)} risk lines complete (6 or more)")
say("Tangen" in open(FILES[6]).read(),
    "the decision-maker is on the contact sheet")
stops = [x for x in body(FILES[8]) if x.startswith("- ")]
say(len(stops) >= 5, f"{len(stops)} stop conditions (5 or more)")
for f in (FILES[1], FILES[7], FILES[9]):
    say(len(body(f)) >= 5, f"{f} has something in it")
print("The package is complete." if not bad
      else f"{bad} things to fix.")
sys.exit(1 if bad else 0)
