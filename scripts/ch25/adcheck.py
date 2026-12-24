#!/usr/bin/env python3
"""Check an Active Directory domain against directory-standard.csv.
It only reads, with an ordinary account, over LDAPS.

Usage: python3 adcheck.py DC USER@DOMAIN [--today YYYY-MM-DD]
       [--detail Dnn,Dnn] [--sysvol FOLDER]
The password comes from the environment variable ADPASS, so that it
stays out of the process list and the shell history."""
import argparse
import csv
import datetime as dt
import os
import re
import ssl
import sys
import uuid

import ldap3
from impacket.ldap import ldaptypes
from ldap3.protocol.microsoft import security_descriptor_control

HERE = os.path.dirname(os.path.abspath(__file__))
DISABLED, UNCONSTRAINED = 0x2, 0x80000
NO_PREAUTH, TRANSITION = 0x400000, 0x1000000
DC_FLAG = 0x2000
MEMBER = "bf9679c0-0de6-11d0-a285-00aa003049e2"
REPL = {"1131f6aa-9c07-11d1-f79f-00c04fc2dcd2",    # changes
        "1131f6ad-9c07-11d1-f79f-00c04fc2dcd2"}    # changes, all
IN_CHAIN = "1.2.840.113556.1.4.1941"      # follow nested groups
OLD = re.compile(r"Windows (10|8|7|Server 20(03|08|12))")
WRITE_DACL, WRITE_OWNER = 0x40000, 0x80000
GENERIC_ALL, WRITE_PROP, CONTROL = 0xF01FF, 0x20, 0x100
# Tier 0: these may hold powerful rights. Everybody else is reported.
TIER0_RIDS = {"512", "516", "518", "519", "498"}
# The break-glass account, sealed in an envelope, is left out of
# Protected Users so that it still works if Kerberos doesn't.
BREAK_GLASS = "Administrator"
TIER0_SIDS = {"S-1-5-18", "S-1-5-9", "S-1-5-32-544", "S-1-3-0",
              "S-1-5-10"}


class Domain:
    def __init__(self, host, user, password, today):
        tls = ldap3.Tls(validate=ssl.CERT_NONE)   # the lab's own CA
        srv = ldap3.Server(host, port=636, use_ssl=True, tls=tls,
                           get_info=ldap3.ALL)
        self.c = ldap3.Connection(srv, user, password,
                                  auto_bind=True)
        self.base = srv.info.other["defaultNamingContext"][0]
        self.today = today
        # Accounts the owner has decided to treat as Tier 0.
        t = os.path.join(HERE, "tier0.txt")
        self.tier0 = set(open(t).read().split()) \
            if os.path.exists(t) else set()
        self.names = {}
        for e in self.find("(objectSid=*)",
                           ["objectSid", "sAMAccountName"]):
            self.names[str(e["objectSid"])] = (
                str(e["sAMAccountName"] or e["name"]))
        root = self.find("(objectClass=domain)", ["*"],
                         ldap3.BASE)[0]
        self.root = root
        self.sid = str(root["objectSid"])

    def find(self, flt, attrs, scope=ldap3.SUBTREE, base=None,
             controls=None):
        out = []
        for r in self.c.extend.standard.paged_search(
                base or self.base, flt, scope, attributes=attrs,
                paged_size=500, controls=controls, generator=True):
            if r["type"] == "searchResEntry":
                a = {k: v for k, v in r["attributes"].items()}
                a["dn"] = r["dn"]
                a["name"] = r["dn"].split(",")[0][3:]
                out.append(Entry(a))
        return out

    def group(self, rid):
        return self.find(f"(objectSid={self.sid}-{rid})",
                         ["member"])[0]

    def members(self, dn):
        """Every enabled account in a group, nested ones included."""
        return [e for e in self.find(
            f"(&(objectCategory=person)(memberOf:{IN_CHAIN}:={dn}))",
            ACCOUNT) if not e.flag(DISABLED)]

    def rights(self, dn):
        """(who, right) for every entry in an object's access list
        that would let a non-Tier 0 account take it over."""
        e = self.find("(objectClass=*)", ["nTSecurityDescriptor"],
                      ldap3.BASE, dn,
                      security_descriptor_control(sdflags=4))[0]
        sd = ldaptypes.SR_SECURITY_DESCRIPTOR(
            data=e["nTSecurityDescriptor"])
        for ace in sd["Dacl"].aces:
            kind = ace["TypeName"]
            if "ALLOWED" not in kind or ace["AceFlags"] & 0x8:
                continue                  # deny, or inherit-only
            a = ace["Ace"]
            sid = a["Sid"].formatCanonical()
            if sid in TIER0_SIDS or (
                    sid.startswith(self.sid + "-")
                    and sid.rsplit("-", 1)[1] in TIER0_RIDS):
                continue
            mask, obj = a["Mask"]["Mask"], ""
            if "OBJECT" in kind and a["ObjectTypeLen"]:
                obj = str(uuid.UUID(bytes_le=a["ObjectType"]))
            who = self.names.get(sid, sid)
            if not obj and mask & GENERIC_ALL == GENERIC_ALL:
                yield who, "full control"
            elif mask & (WRITE_DACL | WRITE_OWNER):
                yield who, "change the permissions"
            elif obj in REPL and mask & CONTROL:
                yield who, "replicate " + (
                    "all" if obj.startswith("1131f6ad") else "changes")
            elif obj == MEMBER and mask & WRITE_PROP:
                yield who, "change the members"
            elif not obj and mask & WRITE_PROP:
                yield who, "write every property"


class Entry(dict):
    def __getitem__(self, k):
        v = self.get(k)
        if isinstance(v, list):
            return v[0] if v else None
        return v

    def flag(self, bit):
        return bool(int(self["userAccountControl"] or 0) & bit)

    def day(self, k):
        v = self[k]
        if isinstance(v, dt.datetime) and v.year > 1601:
            return v.date()
        return None


ACCOUNT = ["sAMAccountName", "userAccountControl", "pwdLastSet",
           "lastLogonTimestamp", "servicePrincipalName",
           "description", "distinguishedName", "operatingSystem"]


def days(d, day):
    return (d.today - day).days if day else 99999


def run_checks(d, sysvol):
    """Return {id: (list of problems, or None if not checked)}."""
    people = [e for e in d.find("(&(objectCategory=person)"
                                "(objectClass=user))", ACCOUNT)
              if not e.flag(DISABLED)]
    comps = [e for e in d.find("(objectCategory=computer)", ACCOUNT)
             if not e.flag(DISABLED)]
    name = lambda e: e["sAMAccountName"]
    da = d.members(d.group(512)["dn"])
    protected = {name(e) for e in d.members(d.group(525)["dn"])}
    service = [e for e in people if e["servicePrincipalName"]
               or "Service" in e["dn"]]
    svc = {name(e) for e in service}
    krb = d.find("(sAMAccountName=krbtgt)", ACCOUNT)[0]
    r = {}
    r["D01"] = [name(e) for e in da] if len(da) > 4 else []
    r["D02"] = [name(e) for e in da if name(e) in svc
                or not (name(e).startswith("adm-")
                        or name(e) == BREAK_GLASS)]
    r["D03"] = [name(e) for e in da if name(e) not in protected
                and name(e) != BREAK_GLASS]
    k = krb.day("pwdLastSet")
    r["D04"] = [f"krbtgt, set {k}"] if days(d, k) > 365 else []
    r["D05"] = [f"{name(e)}, last used {e.day('lastLogonTimestamp')}"
                for e in people + comps
                if e["lastLogonTimestamp"]
                and days(d, e.day("lastLogonTimestamp")) > 180]
    r["D06"] = [f"{name(e)}, set {e.day('pwdLastSet')}"
                for e in service if days(d, e.day("pwdLastSet")) > 365]
    r["D07"] = [name(e) for e in people if e.flag(NO_PREAUTH)]
    r["D08"] = [name(e) for e in people + comps if re.search(
        r"\b(pw|pass(word)?|pwd)\b[ :=]", str(e["description"]), re.I)]
    n = int(d.root["minPwdLength"])
    r["D09"] = [f"minimum length is {n}"] if n < 14 else []
    n = int(d.root["lockoutThreshold"])
    r["D10"] = [f"lockout threshold is {n}" + " (never)" * (n == 0)] \
        if n == 0 or n > 10 else []
    r["D11"] = [name(e) for e in people + comps
                if e.flag(UNCONSTRAINED) and not e.flag(DC_FLAG)]
    r["D12"] = [name(e) for e in people + comps if e.flag(TRANSITION)]
    n = int(d.root["ms-DS-MachineAccountQuota"] or 0)
    r["D13"] = [f"every user may add {n} computers"] if n else []
    r["D14"] = []
    for w, x in sorted(set(d.rights(d.base))):
        if x == "replicate changes":
            continue
        if w not in d.tier0:
            r["D14"].append(f"{w}: {x}")
        dn = d.find(f"(sAMAccountName={w})", ["member"])
        r["D14"] += [f"{w}: {u} has '{v}'"
                     for e in dn for u, v in d.rights(e["dn"])]
    r["D15"] = []
    ou = "OU=Domain Controllers," + d.base
    link = d.find("(objectClass=*)", ["gPLink"], ldap3.BASE, ou)[0]
    for g in re.findall(r"LDAP://([^;]+);", link["gPLink"] or "", re.I):
        p = d.find("(objectClass=*)", ["displayName"], ldap3.BASE, g)[0]
        r["D15"] += [f"policy '{p['displayName']}': {w}, {x}"
                     for w, x in d.rights(g)]
    r["D16"] = None
    if sysvol:
        r["D16"] = []
        for folder, _, files in os.walk(sysvol):
            for f in files:
                path = os.path.join(folder, f)
                text = open(path, errors="replace").read()
                if f.endswith(".xml") and re.search(
                        r'cpassword="[^"]', text):
                    r["D16"].append(f"{f}, in policy " + re.search(
                        r"\{[^}]+\}", path).group(0))
    r["D17"] = [f"{name(e)}, {e['operatingSystem']}" for e in comps
                if OLD.search(str(e["operatingSystem"]))]
    return r


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dc")
    p.add_argument("user")
    p.add_argument("--today", default=str(dt.date.today()))
    p.add_argument("--detail")
    p.add_argument("--sysvol")
    a = p.parse_args()
    d = Domain(a.dc, a.user, os.environ["ADPASS"],
               dt.date.fromisoformat(a.today))
    res = run_checks(d, a.sysvol)
    std = list(csv.DictReader(open(
        os.path.join(HERE, "directory-standard.csv"))))
    if a.detail:
        for i in a.detail.split(","):
            found = res[i] if i == "D14" else sorted(res[i] or [])
            for line in found or ["nothing found"]:
                print(f"{i} {line}")
        return
    bad = 0
    for s in std:
        found = res[s["id"]]
        word = ("SKIP" if found is None else
                "FAIL" if found else "PASS")
        bad += word == "FAIL"
        count = f" ({len(found)})" if found else ""
        print(f"{word} {s['id']} {s['requirement']}{count}")
    print(f"{bad} of {len(std)} requirements fail")
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
