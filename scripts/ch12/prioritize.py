#!/usr/bin/env python3
"""Rank findings by known exploitation, likely exploitation and severity.

    python3 prioritize.py triage.csv --epss epss.json --kev kev.json

triage.csv has a header line and these columns:
    id,host,finding,cve,cvss
"cve" may hold several CVEs separated by spaces, or be empty. "cvss"
is the base score you chose to record (say which version in your notes).
epss.json is the answer from https://api.first.org/data/v1/epss for those
CVEs, and kev.json is CISA's Known Exploited Vulnerabilities catalog.

The rule is deliberately simple, so you can explain it to a client:
    P1  fix now         on the KEV list, or EPSS >= 0.10 with CVSS >= 7.0
    P2  this cycle      CVSS >= 7.0, or EPSS >= 0.10
    P3  plan it         CVSS >= 4.0
    P4  track it        everything else
Within a band, higher EPSS comes first, then higher CVSS. The output is a
starting order, not a verdict: you still weigh exposure and the asset.
"""
import argparse
import csv
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--epss", required=True)
    ap.add_argument("--kev", required=True)
    a = ap.parse_args()

    epss = {d["cve"]: float(d["epss"])
            for d in json.load(open(a.epss))["data"]}
    kev = {v["cveID"] for v in json.load(open(a.kev))["vulnerabilities"]}

    rows = []
    for r in csv.DictReader(open(a.csv)):
        cves = r["cve"].split()
        cvss = float(r["cvss"] or 0)
        e = max((epss.get(c, 0.0) for c in cves), default=None)
        on_kev = any(c in kev for c in cves)
        if on_kev or (e is not None and e >= 0.10 and cvss >= 7.0):
            p = 1
        elif cvss >= 7.0 or (e is not None and e >= 0.10):
            p = 2
        elif cvss >= 4.0:
            p = 3
        else:
            p = 4
        rows.append((p, -(e or 0), -cvss, r["id"], r["host"],
                     r["finding"], cvss, e, on_kev))

    rows.sort()
    print(f"{'P':<3}{'ID':<5}{'Host':<13}{'CVSS':>4} {'EPSS':>6} KEV  Finding")
    for p, _, _, fid, host, finding, cvss, e, on_kev in rows:
        es = f"{e:.3f}" if e is not None else "-"
        print(f"P{p:<2}{fid:<5}{host:<13}{cvss:>4} {es:>6} "
              f"{'yes' if on_kev else 'no ':<4} {finding}")


if __name__ == "__main__":
    main()
