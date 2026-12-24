#!/usr/bin/env python3
"""Check access point configurations (hostapd's format) against
Corvane's Wireless Standard. Reads files, nothing else.

Usage: python3 apaudit.py FILE..."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def networks(path):
    """One dict of settings per network name in the file."""
    nets = [{}]
    for line in open(path):
        key, sep, value = line.strip().partition("=")
        if not sep or key.startswith("#"):
            continue
        if key == "bss":
            nets.append({})
        nets[-1][key] = value
    return nets


def check(n):
    """The requirements this network fails, with the reason."""
    wpa = int(n.get("wpa", 0))
    akm = n.get("wpa_key_mgmt", "").split()
    ciphers = n.get("wpa_pairwise", "") + n.get("rsn_pairwise", "")
    phrase = n.get("wpa_passphrase") or n.get("sae_password")
    if not wpa:
        yield "W01", "open: no encryption"
    if wpa & 1 or "TKIP" in ciphers:
        yield "W02", "accepts " + ("WPA and " if wpa & 1 else "") + "TKIP"
    if int(n.get("ieee80211w", 0)) == 0:
        yield "W03", "PMF is off"
    if phrase and len(phrase) < 20:
        yield "W04", f"passphrase has {len(phrase)} characters"
    if int(n.get("wps_state", 0)):
        yield "W05", "WPS is on"
    if any("EAP" in a for a in akm) and any(
            "PEAP" in x or "TTLS" in x for x in open(os.path.join(
                HERE, os.path.basename(n["eap_user_file"])))):
        yield "W06", "accepts a password (PEAP)"
    if not any("EAP" in a for a in akm) and n.get("ap_isolate") != "1":
        yield "W07", "isolation is off"
    if n.get("ignore_broadcast_ssid", "0") != "0":
        yield "W08", "hidden name"


total = 0
for path in sys.argv[1:]:
    for net in networks(path):
        bad = list(check(net))
        total += len(bad)
        print(f"{os.path.basename(path)}: {net['ssid']}"
              + ("" if bad else "  ok"))
        for i, why in bad:
            print(f"  FAIL {i} {why}")
print(f"{total} failures")
