#!/usr/bin/env python3
"""Write the training internet's record data from facts.py.

Output (under ../): zones/, data/whois/, data/rdap/, data/crt/,
data/pdns.json, data/scan.json. Run in the lab's Kali container,
which has python3-cryptography:  python3 make_records.py
"""
import ipaddress
import json
import os
from datetime import datetime, timezone

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from cryptography.x509.oid import NameOID

import facts as F

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def path(*p):
    full = os.path.join(OUT, *p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    return full


def write(rel, text):
    with open(path(*rel.split("/")), "w") as f:
        f.write(text)


# ---------------------------------------------------------------- DNS
def zones():
    soa = (f"@ 900 IN SOA {F.NS[0]}. awsdns-hostmaster.amazon.com. "
           "( 1 7200 900 1209600 86400 )")
    lines = [f"$ORIGIN {F.DOMAIN}.", "$TTL 300", soa]
    lines += [f"@ 172800 IN NS {n}." for n in F.NS]
    for name, rtype, value in F.RECORDS:
        if rtype == "TXT":
            # Split long strings into 255-byte chunks, as DNS requires.
            chunks = [value[i:i + 255] for i in range(0, len(value), 255)]
            value = " ".join(f'"{c}"' for c in chunks)
        lines.append(f"{name} IN {rtype} {value}")
    write("zones/corvane.example.zone", "\n".join(lines) + "\n")

    rev = ["$ORIGIN 113.0.203.in-addr.arpa.", "$TTL 3600",
           f"@ IN SOA {F.NS[0]}. awsdns-hostmaster.amazon.com. "
           "( 1 7200 900 1209600 86400 )"]
    rev += [f"@ IN NS {n}." for n in F.NS]
    rev += [f"{k} IN PTR {v}" for k, v in sorted(F.PTR.items())]
    write("zones/113.0.203.in-addr.arpa.zone", "\n".join(rev) + "\n")


# ------------------------------------------------------- RDAP / WHOIS
def vcard(fn, email=None, kind="org"):
    card = [["version", {}, "text", "4.0"], ["fn", {}, "text", fn],
            ["kind", {}, "text", kind]]
    if email:
        card.append(["email", {}, "text", email])
    return ["vcard", card]


def rdap_domain():
    d = F.DOMAIN_REG
    doc = {
        "rdapConformance": ["rdap_level_0", "icann_rdap_response_profile_1"],
        "objectClassName": "domain",
        "handle": "D402113-EXAMPLE",
        "ldhName": F.DOMAIN,
        "status": d["status"],
        "events": [
            {"eventAction": "registration", "eventDate": d["created"]},
            {"eventAction": "last changed", "eventDate": d["updated"]},
            {"eventAction": "expiration", "eventDate": d["expires"]},
        ],
        "nameservers": [{"objectClassName": "nameserver",
                         "ldhName": n} for n in F.NS],
        "secureDNS": {"delegationSigned": False},
        "entities": [
            {"objectClassName": "entity", "roles": ["registrar"],
             "publicIds": [{"type": "IANA Registrar ID",
                            "identifier": d["registrar_id"]}],
             "vcardArray": vcard(d["registrar"]),
             "entities": [{"objectClassName": "entity", "roles": ["abuse"],
                           "vcardArray": vcard("Abuse contact",
                                               d["abuse"])}]},
            {"objectClassName": "entity", "roles": ["registrant"],
             "remarks": [{"title": "REDACTED FOR PRIVACY",
                          "description": ["Some of the data in this "
                                          "object has been removed."]}],
             "vcardArray": ["vcard", [
                 ["version", {}, "text", "4.0"],
                 ["fn", {}, "text", ""],
                 ["org", {}, "text", "Corvane Logistics Ltd."],
                 ["adr", {"cc": "XH"}, "text",
                  ["", "", "", "", "Port Halden", "", ""]]]]},
        ],
        "notices": [{"title": "Training data",
                     "description": ["Fictional record served by the "
                                     "Corvane lab's training internet."]}],
    }
    write(f"data/rdap/domain/{F.DOMAIN}.json", json.dumps(doc, indent=2))

    w = [
        f"Domain Name: {F.DOMAIN.upper()}",
        "Registry Domain ID: D402113-EXAMPLE",
        "Registrar WHOIS Server: whois.osint.test",
        f"Updated Date: {d['updated']}",
        f"Creation Date: {d['created']}",
        f"Registry Expiry Date: {d['expires']}",
        f"Registrar: {d['registrar']}",
        f"Registrar IANA ID: {d['registrar_id']}",
        f"Registrar Abuse Contact Email: {d['abuse']}",
    ]
    for s in d["status"]:
        camel = s.split()[0] + "".join(x.title() for x in s.split()[1:])
        w.append(f"Domain Status: {camel}")
    w += ["Registrant Name: REDACTED FOR PRIVACY",
          "Registrant Organization: Corvane Logistics Ltd.",
          "Registrant City: Port Halden",
          "Registrant Country: XH",
          "Registrant Email: Please query the RDAP service of the "
          "registrar"]
    w += [f"Name Server: {n.upper()}" for n in F.NS]
    w += ["DNSSEC: unsigned",
          f">>> Last update of WHOIS database: {F.TODAY}T07:00:00Z <<<",
          "", "Training data: fictional record served by the Corvane "
          "lab."]
    write(f"data/whois/{F.DOMAIN}.txt", "\n".join(w) + "\n")


def rdap_networks():
    for n in F.NETWORKS:
        net = ipaddress.ip_network(n["cidr"])
        ents = [{"objectClassName": "entity", "handle": n["name"][:12],
                 "roles": ["registrant"], "vcardArray": vcard(n["org"])}]
        if n["abuse"]:
            ents.append({"objectClassName": "entity", "roles": ["abuse"],
                         "vcardArray": vcard("Abuse", n["abuse"])})
        doc = {"rdapConformance": ["rdap_level_0"],
               "objectClassName": "ip network", "handle": n["handle"],
               "startAddress": str(net.network_address),
               "endAddress": str(net.broadcast_address),
               "ipVersion": "v4", "name": n["name"], "type": "ASSIGNED",
               "cidr0_cidrs": [{"v4prefix": str(net.network_address),
                                "length": net.prefixlen}],
               "events": [{"eventAction": "registration",
                           "eventDate": n["registered"] + "T00:00:00Z"},
                          {"eventAction": "last changed",
                           "eventDate": n["changed"] + "T00:00:00Z"}],
               "entities": ents}
        if n.get("country"):
            doc["country"] = n["country"]
        if n.get("remark"):
            doc["remarks"] = [{"description": [n["remark"]]}]
        write(f"data/rdap/ip/{n['handle']}.json", json.dumps(doc, indent=2))
        w = [f"NetRange:       {net.network_address} - "
             f"{net.broadcast_address}",
             f"CIDR:           {n['cidr']}",
             f"NetName:        {n['name']}",
             f"NetHandle:      {n['handle']}",
             f"Organization:   {n['org']}",
             f"RegDate:        {n['registered']}",
             f"Updated:        {n['changed']}"]
        if n.get("country"):
            w.append(f"Country:        {n['country']}")
        if n["abuse"]:
            w.append(f"OrgAbuseEmail:  {n['abuse']}")
        if n.get("remark"):
            w.append(f"Comment:        {n['remark']}")
        write(f"data/whois/{n['handle']}.txt", "\n".join(w) + "\n")


# -------------------------------------------------------------- CT
def parse_dn(dn):
    oids = {"C": NameOID.COUNTRY_NAME, "O": NameOID.ORGANIZATION_NAME,
            "CN": NameOID.COMMON_NAME}
    return x509.Name([x509.NameAttribute(oids[k], v) for k, v in
                      (p.split("=", 1) for p in dn.split(", "))])


def day(s):
    return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def ct():
    ca_keys = {k: ec.generate_private_key(ec.SECP384R1()) for k in F.CAS}
    rows = []
    for cid, ca, sans, nb, na, logged in F.CERTS:
        key = (rsa.generate_private_key(65537, 2048) if ca == "ov"
               else ec.generate_private_key(ec.SECP256R1()))
        subject = [x509.NameAttribute(NameOID.COMMON_NAME, sans[0])]
        if ca == "ov":
            subject = [x509.NameAttribute(NameOID.COUNTRY_NAME, "XH"),
                       x509.NameAttribute(NameOID.LOCALITY_NAME,
                                          "Port Halden"),
                       x509.NameAttribute(NameOID.ORGANIZATION_NAME,
                                          "Corvane Logistics Ltd.")
                       ] + subject
        serial = int.from_bytes(os.urandom(16), "big") >> 1
        cert = (x509.CertificateBuilder()
                .subject_name(x509.Name(subject))
                .issuer_name(parse_dn(F.CAS[ca]))
                .public_key(key.public_key())
                .serial_number(serial)
                .not_valid_before(day(nb))
                .not_valid_after(day(na).replace(hour=23, minute=59,
                                                 second=59))
                .add_extension(x509.SubjectAlternativeName(
                    [x509.DNSName(s) for s in sans]), critical=False)
                .add_extension(x509.BasicConstraints(ca=False,
                                                     path_length=None),
                               critical=True)
                .add_extension(x509.ExtendedKeyUsage(
                    [x509.oid.ExtendedKeyUsageOID.SERVER_AUTH]),
                    critical=False)
                .sign(ca_keys[ca], hashes.SHA384()))
        write(f"data/crt/{cid}.pem",
              cert.public_bytes(serialization.Encoding.PEM).decode())
        rows.append({
            "issuer_ca_id": 90001 if ca == "dv" else 90002,
            "issuer_name": F.CAS[ca],
            "common_name": sans[0],
            "name_value": "\n".join(sans),
            "id": cid,
            "entry_timestamp": logged + ".412",
            "not_before": nb + "T00:00:00",
            "not_after": na + "T23:59:59",
            "serial_number": f"{serial:032x}",
            "result_count": len(sans) + 1,
        })
    rows.sort(key=lambda r: r["id"], reverse=True)
    write("data/crt/index.json", json.dumps(rows, indent=1))


# ------------------------------------------------------ pDNS / scan
def pdns():
    out = []
    for rrname, rrtype, rdata, first, last, count in F.PDNS:
        out.append({"count": count, "origin": "training-sensor-3",
                    "rdata": rdata, "rrname": rrname, "rrtype": rrtype,
                    "time_first": F.epoch(first),
                    "time_last": F.epoch(last)})
    write("data/pdns.json", json.dumps(out, indent=1))


def scan():
    hosts = []
    for ip, h in F.SCAN.items():
        doc = {"ip": ip, "hostnames": h["hostnames"],
               "last_seen": F.SCAN_DATES[ip],
               "org": next(n["org"] for n in F.NETWORKS
                           if ipaddress.ip_address(ip) in
                           ipaddress.ip_network(n["cidr"])),
               "ports": [p["port"] for p in h["ports"]],
               "data": h["ports"]}
        hosts.append(doc)
    write("data/scan.json", json.dumps(hosts, indent=1))


if __name__ == "__main__":
    zones()
    rdap_domain()
    rdap_networks()
    ct()
    pdns()
    scan()
    print("records written to", os.path.abspath(OUT))
