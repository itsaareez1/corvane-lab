#!/usr/bin/env python3
"""Draw a first network diagram from Nmap XML output (Chapter 11).

    python3 nmap2dot.py SCAN.xml [NOTES.csv] > dmz.dot
    dot -Tpng dmz.dot -o dmz.png

Every host that's up becomes a box listing its open ports. NOTES.csv,
if given, adds what scanning can't see: lines of
    address,label,seen-from,how-you-know
for hosts outside the scope. They're drawn dashed, joined to the
in-scope host that revealed them, and never scanned.
"""
import csv
import sys
import xml.etree.ElementTree as ET


def esc(s):
    return s.replace('"', '\\"')


def main(xml_file, notes=None):
    root = ET.parse(xml_file).getroot()
    hosts = []
    for h in root.findall("host"):
        if h.find("status").get("state") != "up":
            continue
        addr = h.find("address[@addrtype='ipv4']").get("addr")
        name = h.find("hostnames/hostname")
        ports = []
        for p in h.findall("ports/port"):
            if p.find("state").get("state") != "open":
                continue
            svc = p.find("service")
            what = "?"
            if svc is not None:
                what = svc.get("name")
                if svc.get("tunnel") == "ssl":
                    what = "ssl/" + what
                if svc.get("product"):
                    what += " (" + svc.get("product")[:28] + ")"
            ports.append(f"{p.get('portid')}/{p.get('protocol')} {what}")
        hosts.append((addr, name.get("name") if name is not None else "",
                      ports))
    hosts.sort(key=lambda x: tuple(int(o) for o in x[0].split(".")))
    out = ["graph dmz {", '  rankdir=LR; node [shape=box, fontname="Helvetica",'
           ' fontsize=10]; edge [color="#555555"];',
           '  dmz [shape=ellipse, label="DMZ\\n10.10.20.0/24"];']
    for addr, name, ports in hosts:
        label = "\\n".join([f"{addr}  {name}".strip()] + ports[:8] +
                           (["..."] if len(ports) > 8 else []))
        out.append(f'  "{addr}" [label="{esc(label)}"];')
        out.append(f'  dmz -- "{addr}";')
    if notes:
        for row in csv.reader(open(notes)):
            if not row or row[0].startswith("#"):
                continue
            addr, label, seen_from, how = row
            out.append(f'  "{addr}" [style=dashed, label="{esc(addr)}  '
                       f'{esc(label)}\\nnot scanned: {esc(how)}"];')
            out.append(f'  "{seen_from}" -- "{addr}" [style=dashed];')
    out.append("}")
    print("\n".join(line for line in out if line))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3])
