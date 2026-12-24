#!/usr/bin/env python3
"""Play the 40 pilot mailboxes. Runs in "outside". One second here is
one minute in the story, counted from delivery. Each mailbox follows its line in
pilot-plan.csv: open (load the pictures), click, report."""
import csv
import email
import email.policy
import json
import re
import threading
import time
import urllib.request

WEB = "http://10.10.90.25:8025"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(
        url, headers=UA), timeout=10).read()


def person(row):
    box = row["mailbox"]
    mine = [m for m in json.loads(get(f"{WEB}/list?box={box}"))
            if m["folder"] == "Inbox" and "corvane-notice" in m["sender"]]
    if not mine:
        return
    msg = email.message_from_bytes(
        get(f"{WEB}/raw?box={box}&id={mine[-1]['id']}"),
        policy=email.policy.default)
    text = msg.get_body(("html",)).get_content()
    link = re.search(r'href="(http[^"]+rid=(\w+))"', text)
    site, rid = link.group(1).split("?")[0].rstrip("/"), link.group(2)
    steps = {"open": f"{site}/track?rid={rid}", "click": link.group(1),
             "report": f"{site}/report?rid={rid}"}
    a = re.match(r"(\d+)\.M(\d+)", mine[-1]["id"])   # when it arrived
    start = max(int(a[1]) + int(a[2]) / 1e6, NOW - 6)
    todo = sorted((float(row[k]), u) for k, u in steps.items() if row[k])
    for minute, url in todo:
        time.sleep(max(0, start + minute - time.time()))
        get(url)


NOW = time.time()
jobs = [threading.Thread(target=person, args=(r,))
        for r in csv.DictReader(open("pilot-plan.csv"))]
for j in jobs:
    j.start()
for j in jobs:
    j.join()
print(f"{len(jobs)} mailboxes played, 45 minutes of story time")
