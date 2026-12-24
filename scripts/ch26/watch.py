#!/usr/bin/env python3
"""A very small wireless intrusion detector: compare a capture with the
list of approved access points and say what needs a look.

Usage: python3 watch.py FILE"""
import collections
import csv
import os
import sys

from airsurvey import HERE, frames, survey

rows = list(csv.DictReader(open(os.path.join(HERE, "approved-aps.csv"))))
ours = {r["bssid"] for r in rows}
names = {r["network"] for r in rows}
alerts = 0


def alert(level, text):
    global alerts
    alerts += 1
    print(f"{level:6} {text}")


nets = survey(sys.argv[1])
for b, n in sorted(nets.items()):
    if b in ours:
        continue
    if n["ssid"] in names:
        alert("HIGH", f"{b} uses our name {n['ssid']}, channel "
                      f"{n['ch']}, {n['sec']}")
    else:
        alert("look", f"{b} {n['ssid'] or '(hidden)'}, channel "
                      f"{n['ch']}, isn't on the list")
drops = collections.Counter(
    r[1] for r in frames(sys.argv[1], "wlan.fc.type_subtype in {10, 12}"))
for b, n in drops.items():
    if n >= 10:
        alert("HIGH", f"{n} disconnect frames in the name of {b}")
print(f"{alerts} alerts")
