#!/usr/bin/env python3
"""Print a Greenbone report as a short findings table.

Reads the XML that gvm-cli prints for <get_reports .../> on standard
input. By default it lists every result with a severity above 0
(log-level results are left out), highest first:

    ./gmp.sh '<get_reports report_id="..." details="1"
      filter="rows=-1 min_qod=70"/>' | ./gvm_findings.py

or, more simply, with last-report.sh (Chapter 12):

    ./last-report.sh "ftp01 full and fast (unauthenticated)" | ./gvm_findings.py

Options:
    --summary        one line per host: counts by severity band
    --min N          only results with severity N or more
    --host ADDR      only results for this host
    --cves           add the CVE list (first three, then "+N")
    --width N        cut the name column to N characters (default 38, or 30 with --delta)
    --delta          for a delta report (delta-report.sh, Chapter 13):
                     show whether each result is new, gone, same or
                     changed since the previous report

Bands follow CVSS: High 7.0-10.0, Medium 4.0-6.9, Low 0.1-3.9.
"""
import argparse
import sys
import xml.etree.ElementTree as ET


def band(sev):
    if sev >= 7.0:
        return "High"
    if sev >= 4.0:
        return "Medium"
    if sev > 0:
        return "Low"
    return "Log"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--min", type=float, default=0.1)
    ap.add_argument("--host")
    ap.add_argument("--cves", action="store_true")
    ap.add_argument("--width", type=int)
    ap.add_argument("--delta", action="store_true")
    a = ap.parse_args()

    root = ET.fromstring(sys.stdin.read())
    report = root.find("report/report")
    if report is None:
        sys.exit("no report in the input: " + root.get("status_text", ""))
    rows = []
    for r in report.findall("results/result"):
        host = (r.findtext("host") or "").strip()
        sev = float(r.findtext("severity") or 0)
        if sev < a.min or (a.host and host != a.host):
            continue
        cves = [x.get("id") for x in r.findall("nvt/refs/ref")
                if x.get("type") == "cve"]
        rows.append((host, r.findtext("port"), sev,
                     r.findtext("qod/value"), r.findtext("name"), cves,
                     (r.findtext("delta") or "").strip()))

    order = {"gone": 0, "new": 1, "changed": 2, "same": 3}

    def key(row):
        d = order.get(row[6], 4) if a.delta else 0
        return (d, -row[2], tuple(int(p) for p in row[0].split(".")), row[4])
    rows.sort(key=key)
    width = a.width or (30 if a.delta else 38)

    if a.summary:
        hosts = {}
        for host, _, sev, _, _, _, _ in rows:
            hosts.setdefault(host, {"High": 0, "Medium": 0, "Low": 0})
            hosts[host][band(sev)] += 1
        print(f"{'Host':<13} {'High':>4} {'Medium':>6} {'Low':>4}")
        for host in sorted(hosts, key=lambda h: tuple(map(int, h.split(".")))):
            c = hosts[host]
            print(f"{host:<13} {c['High']:>4} {c['Medium']:>6} {c['Low']:>4}")
        return

    head = f"{'Host':<12} {'Port':<9} {'Sev':>4} {'QoD':>3}  Name"
    print(f"{'Delta':<8}" + head if a.delta else head)
    for host, port, sev, qod, name, cves, delta in rows:
        port = port.replace("general/", "gen/")
        name = name if len(name) <= width else name[:width - 3] + "..."
        line = f"{host:<12} {port:<9} {sev:>4} {qod:>3}  {name}"
        if a.delta:
            line = f"{delta or '?':<8}" + line
        if a.cves and cves:
            more = f" +{len(cves) - 3}" if len(cves) > 3 else ""
            line += "\n" + " " * 33 + " ".join(cves[:3]) + more
        print(line)


if __name__ == "__main__":
    main()
