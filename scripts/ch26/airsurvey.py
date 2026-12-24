#!/usr/bin/env python3
"""List the wireless networks in a capture and compare them with the
list of approved access points. Reads a file, sends nothing.

Usage: python3 airsurvey.py FILE [--clients]"""
import collections
import csv
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AKM = {"1": "802.1X", "2": "PSK", "5": "802.1X", "6": "PSK",
       "8": "SAE", "18": "OWE"}
FIELDS = ("wlan.fc.type_subtype wlan.bssid wlan.sa wlan.ssid "
          "wlan_radio.channel wlan.fixed.capabilities.privacy "
          "wlan.rsn.akms.type wlan.rsn.pcs.type wlan.wfa.ie.wpa.version "
          "wlan.rsn.capabilities.mfpc wlan.rsn.capabilities.mfpr "
          "wps.wifi_protected_setup_state").split()


def frames(path, want):
    """Rows of FIELDS for the frames that match a display filter."""
    cmd = ["tshark", "-r", path, "-Y", want, "-T", "fields"]
    for f in FIELDS:
        cmd += ["-e", f]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    for line in out.splitlines():
        r = (line.split("\t") + [""] * len(FIELDS))[:len(FIELDS)]
        name = "" if "MISSING" in r[3] else r[3]
        r[3] = bytes.fromhex(name).decode("utf-8", "replace").strip("\0")
        yield r


def survey(path):
    """{bssid: facts} from the beacons."""
    nets = {}
    for _, b, _, ssid, ch, priv, akm, pcs, wpa, pc, pr, wps in frames(
            path, "wlan.fc.type_subtype == 8"):
        kinds = sorted({AKM.get(a, a) for a in akm.split(",") if a})
        sec = "open"
        if priv == "True":
            sec = "WPA3" if set(kinds) == {"SAE"} else "WPA2"
            sec += "+3" if len(kinds) > 1 else ""
            sec = ("WPA+" if wpa else "") + sec + " " + "/".join(kinds)
            sec += " TKIP" if "2" in pcs.split(",") else ""
        nets[b] = dict(ssid=ssid, ch=ch, sec=sec,
                       pmf="must" if pr == "True" else
                       "may" if pc == "True" else "no",
                       wps="WPS" if wps else "-")
    return nets


def main():
    path = sys.argv[1]
    ours = {r["bssid"]: r["ap"] for r in csv.DictReader(
        open(os.path.join(HERE, "approved-aps.csv")))}
    nets = survey(path)
    print(f"{'BSSID':17} {'CH':>3} {'NAME':13} {'SECURITY':18} "
          f"{'PMF':4} WPS LIST")
    for b, n in sorted(nets.items(), key=lambda t: (int(t[1]["ch"]),
                                                    t[0])):
        print(f"{b} {n['ch']:>3} {n['ssid'] or '(hidden)':13} "
              f"{n['sec']:18} {n['pmf']:4} {n['wps']:3} "
              f"{ours.get(b, '?')}")
    if "--clients" in sys.argv:
        seen = collections.defaultdict(set)
        for r in frames(path, "wlan.fc.type_subtype in {0, 2}"):
            seen[r[1]].add((r[2], r[3]))
        for b in sorted(seen):
            for sta, name in sorted(seen[b]):
                print(f"{sta} joins {b}, name {name}")


if __name__ == "__main__":
    main()
