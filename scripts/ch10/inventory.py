#!/usr/bin/env python3
"""Build a first asset inventory for a domain from three passive
sources: certificate transparency, passive DNS and current DNS, then
look up who owns each address with RDAP (Chapter 10).

    python3 inventory.py corvane.example 203.0.113.0/26

Prints a summary table and writes inventory.csv. In the lab it uses
the training internet; on a real engagement you'd point CT, PDNS and
RDAP at real services you're allowed to use.
"""
import csv
import ipaddress
import json
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone

CT = "http://crt.osint.test/?q=%25.{d}&output=json"
PDNS = "http://pdns.osint.test/pdns/query/{q}"
RDAP = "http://rdap.osint.test/ip/{ip}"
DNS = "dns.osint.test"
RFC1918 = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")


def get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return r.read().decode()


def dig(name, rtype):
    out = subprocess.run(["dig", f"@{DNS}", "+short", name, rtype],
                         capture_output=True, text=True).stdout
    return [line.rstrip(".") for line in out.split()]


def owner(ip, cache={}):
    if ip not in cache:
        try:
            doc = json.loads(get(RDAP.format(ip=ip)))
            cache[ip] = doc["entities"][0]["vcardArray"][1][1][3]
        except Exception:
            cache[ip] = "?"
    return cache[ip]


def day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def main(domain, owned):
    owned = ipaddress.ip_network(owned)
    names = {}

    def seen(name, source):
        names.setdefault(name.lower(), {"sources": set(), "first": None,
                                        "last": None})
        names[name.lower()]["sources"].add(source)

    for cert in json.loads(get(CT.format(d=domain))):
        for n in cert["name_value"].split("\n"):
            seen(n, "ct")
    lines = (get(PDNS.format(q=domain)) +
             get(PDNS.format(q="*." + domain))).splitlines()
    for line in lines:
        r = json.loads(line)
        if r["rrtype"] not in ("A", "CNAME"):
            continue
        seen(r["rrname"], "pdns")
        e = names[r["rrname"]]
        e["first"] = min(filter(None, [e["first"], r["time_first"]]))
        e["last"] = max(filter(None, [e["last"], r["time_last"]]))
    for n in list(names):
        if n.startswith("*."):
            continue
        cname = dig(n, "CNAME")
        addrs = [a for a in dig(n, "A") if a[0].isdigit()]
        names[n]["now"] = cname[0] if cname else (addrs[0] if addrs
                                                  else "")
        if names[n]["now"]:
            seen(n, "dns")

    rows = []
    for n in sorted(names, key=lambda x: (x.startswith("*"), x)):
        e = names[n]
        now = e.get("now", "")
        note = ""
        if n.startswith("*."):
            note = "wildcard certificate"
        elif not now:
            note = "no DNS now"
        elif not now[0].isdigit():
            note = "CNAME to " + ".".join(now.split(".")[-2:])
        else:
            ip = ipaddress.ip_address(now)
            if ip in owned:
                note = "in owned range"
            elif any(ip in ipaddress.ip_network(n) for n in RFC1918):
                note = "private address"
            else:
                note = owner(now)
        rows.append({"name": n, "dns_now": now,
                     "first_seen": day(e["first"]) if e["first"] else "",
                     "last_seen": day(e["last"]) if e["last"] else "",
                     "sources": ",".join(sorted(e["sources"])),
                     "note": note})

    with open("inventory.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    short = "." + domain
    print(f"{'name':<14} {'dns now':<13} {'pdns seen':<16} note or owner")
    for r in rows:
        name = r["name"][:-len(short)] if r["name"].endswith(short) \
            else r["name"]
        name = "(apex)" if name == domain else name
        now = r["dns_now"] if len(r["dns_now"]) <= 15 else "(CNAME)"
        span = f"{r['first_seen']}..{r['last_seen'][:4]}" \
            if r["first_seen"] else "-"
        print(f"{name:<14} {now:<13} {span:<16} {r['note']}")
    print(f"\n{len(rows)} names; details in inventory.csv")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
