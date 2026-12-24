#!/usr/bin/env python3
"""Drive GoPhish through its API. LAB ONLY: refuses every address
outside corvane.example's pilot mailboxes.
  campaign.py make            sender, message, page and groups
  campaign.py launch NAME     send it
  campaign.py events NAME     who fetched the links?
  campaign.py results NAME    the numbers for the report
  campaign.py delete          remove campaigns, groups and results"""
import collections
import csv
import datetime
import json
import re
import ssl
import statistics
import sys
import time
import urllib.request

API = "https://127.0.0.1:3333/api/"
KEY = open("/root/ch27/.apikey").read().strip()
OPEN = ssl._create_unverified_context()    # GoPhish's own certificate
SCANNER = "CorvaneLinkScan"
SMALLEST = 5     # never show a group with fewer people in the numbers


def api(path, data=None, method=None):
    r = urllib.request.Request(
        API + path, method=method or ("POST" if data else "GET"),
        data=json.dumps(data).encode() if data else None,
        headers={"Authorization": "Bearer " + KEY,
                 "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, context=OPEN))


def find(kind, name):
    return next((x for x in api(kind + "/") if x["name"] == name), None)


def pilots():
    rows = list(csv.DictReader(open("pilot-plan.csv")))
    for r in rows:
        if not re.fullmatch(r"pilot\d\d", r["mailbox"]):
            sys.exit("not a lab mailbox: " + r["mailbox"])
    return rows


def make():
    api("smtp/", dict(
        name="Lab sender", interface_type="SMTP", host="10.10.90.25:25",
        from_address="Corvane Facilities <desk@corvane-notice.example>",
        ignore_cert_errors=True, headers=[
            {"key": "X-Corvane-Test", "value": "CHG-0460"}]))
    api("templates/", dict(
        name="Parking map", subject="New parking map from Monday",
        html=open("notice.html").read(), text="", attachments=[]))
    api("pages/", dict(name="Practice page", html=open("page.html").read(),
                       capture_credentials=False, capture_passwords=False))
    teams = collections.defaultdict(list)
    for r in pilots():
        teams[r["team"]].append(dict(
            email=r["mailbox"] + "@corvane.example", first_name="Pilot",
            last_name=r["mailbox"][5:], position=r["team"]))
    for team, people in teams.items():
        api("groups/", dict(name=team, targets=people))
        print(f"group {team}: {len(people)} mailboxes")
    print("sender, message and page ready; password capture is off")


def launch(name):
    c = api("campaigns/", dict(
        name=name, template={"name": "Parking map"},
        page={"name": "Practice page"}, smtp={"name": "Lab sender"},
        url="http://desk.corvane-notice.example",
        groups=[{"name": g["name"]} for g in api("groups/")]))
    for _ in range(60):
        time.sleep(0.5)
        s = api(f"campaigns/{c['id']}/summary")["stats"]
        if s["sent"] == s["total"]:
            break
    time.sleep(1)
    s = api(f"campaigns/{c['id']}/summary")["stats"]
    print(f"{name}: {s['total']} mailboxes, {s['sent']} sent, "
          f"{s['opened']} opened, {s['clicked']} clicked")


def events(name):
    """Each web request: (mailbox, what, minutes since the mail was
    sent, address, program). One second is one minute of the story."""
    sent, out = {}, []
    for e in find("campaigns", name)["timeline"]:
        when = datetime.datetime.fromisoformat(e["time"])
        box = e["email"].split("@")[0]
        if e["message"] == "Email Sent":
            sent[box] = when
        if e["details"] and "browser" in e["details"]:
            b = json.loads(e["details"])["browser"]
            out.append((box, e["message"],
                        (when - sent[box]).total_seconds(),
                        b["address"], b["user-agent"]))
    return out


def show_events(name):
    got = events(name)
    seen = collections.Counter((m, a, u[:32]) for _, m, _, a, u in got)
    for (what, addr, ua), n in seen.most_common():
        print(f"{n:>3} x {what:<15}{addr:<14}{ua.strip()}")
    if got:
        print(f"the slowest came {max(g[2] for g in got):.0f} s after "
              "the mail was sent")


def results(name):
    people = [e for e in events(name) if SCANNER not in e[4]]
    first = collections.defaultdict(dict)
    for box, what, when, *_ in people:
        first[what].setdefault(box, round(when))
    clicks, reports = first["Clicked Link"], first["Email Reported"]
    rows = pilots()
    print(f"Mailboxes: {len(rows)}   Followed the link: {len(clicks)}   "
          f"Reported: {len(reports)}")
    print(f"Followed the link and then reported: "
          f"{len(set(clicks) & set(reports))}")
    if reports:
        r1 = min(reports.values())
        print(f"First report: minute {r1}   Half of the reports: by "
              f"minute {statistics.median(reports.values()):.0f}")
        late = [m for m in clicks.values() if m > r1 + 10]
        print(f"Clicks later than 10 minutes after the first report: "
              f"{len(late)} of {len(clicks)}")
    print(f"\n{'Team':<18}{'Mailboxes':>9}{'Link':>6}{'Report':>8}")
    team = {r["mailbox"]: r["team"] for r in rows}
    for t, n in collections.Counter(team.values()).items():
        if n < SMALLEST:
            print(f"{t:<18}{'(too small to show)':>23}")
            continue
        print(f"{t:<18}{n:>9}{sum(team[b] == t for b in clicks):>6}"
              f"{sum(team[b] == t for b in reports):>8}")


def delete():
    n = 0
    for kind in ("campaigns", "groups", "templates", "pages", "smtp"):
        for x in api(kind + "/"):
            api(f"{kind}/{x['id']}", method="DELETE")
            n += 1
    print(f"{n} objects deleted, {len(api('campaigns/'))} campaigns left")


todo = {"make": make, "launch": launch, "events": show_events,
        "results": results, "delete": delete}
if len(sys.argv) < 2 or sys.argv[1] not in todo:
    sys.exit(__doc__)
todo[sys.argv[1]](*sys.argv[2:])
