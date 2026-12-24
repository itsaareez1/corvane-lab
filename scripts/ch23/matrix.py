"""Build a segmentation test matrix from Nmap XML files and compare it
with the policy.

Usage: python3 matrix.py policy.csv SOURCE scan.xml [scan.xml ...]

A port counts as reached if Nmap saw it open or closed: either way,
the probe got through the firewall and the target answered. Filtered
and open|filtered ports count as blocked. SOURCE is "users" or
"it-pcs", the policy's name for where you tested from.
"""
import csv
import sys
import xml.etree.ElementTree as ET

NAMES = {"10.10.10.2": "sw-core01",
         "10.10.10.20": "nms01",
         "10.10.40.30": "db01",
         "10.10.50.10": "siem01",
         "10.10.40.99": "seg-rx (servers)",
         "10.10.10.99": "seg-rx (mgmt)",
         "10.10.50.99": "seg-rx (monitoring)",
         "10.10.60.99": "seg-rx (OT)"}


def expand(spec):
    ports = set()
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        ports.update(range(int(lo), int(hi or lo) + 1))
    return ports


def compact(ports):
    """1,2,3,7 -> '1-3,7', so long runs fit on a line."""
    runs = []
    for p in sorted(ports):
        if runs and p == runs[-1][1] + 1:
            runs[-1][1] = p
        else:
            runs.append([p, p])
    return ",".join(str(a) if a == b else f"{a}-{b}"
                    for a, b in runs) or "-"


policy, names = {}, dict(NAMES)
source = sys.argv[2]
sources = {"users": {"users"},
           "it-pcs": {"users", "it-pcs"}}[source]
with open(sys.argv[1]) as f:
    for row in csv.DictReader(f):
        names[row["target"]] = row["name"]
        if row["from"] in sources:
            key = (row["target"], row["proto"])
            allowed = policy.setdefault(key, set())
            allowed.update(expand(row["ports"]))

reached, covered = {}, {}
for path in sys.argv[3:]:
    root = ET.parse(path).getroot()
    scanned = {i.get("protocol"): expand(i.get("services"))
               for i in root.iter("scaninfo")}
    for host in root.iter("host"):
        addr = host.find("address").get("addr")
        for proto, ports in scanned.items():
            reached.setdefault((addr, proto), set())
            covered.setdefault((addr, proto), set()).update(ports)
        # Ports Nmap lists one by one...
        for p in host.iter("port"):
            if p.find("state").get("state") in ("open", "closed"):
                key = (addr, p.get("protocol"))
                reached[key].add(int(p.get("portid")))
        # ...and the ones it sums up as "Not shown", with their list.
        for extra in host.iter("extraports"):
            if extra.get("state") not in ("open", "closed"):
                continue
            for why in extra.iter("extrareasons"):
                key = (addr, why.get("proto"))
                reached[key].update(expand(why.get("ports")))


def show(ports, key):
    n = len(covered[key])
    if n > 20 and ports == covered[key]:
        return f"all {n}"          # every port the scan tried
    text = compact(ports)
    if len(text) > 19:              # too long for its column
        return f"{len(ports)} ports"
    return text


def order(key):
    return tuple(int(x) for x in key[0].split(".")), key[1]


print(f"{'target':<21}{'proto':<6}{'reached':<20}violations")
for key in sorted(reached, key=order):
    got = reached[key]
    bad = got - policy.get(key, set())
    label = names.get(key[0], key[0])
    print(f"{label:<21}{key[1]:<6}{show(got, key):<20}{show(bad, key)}")
