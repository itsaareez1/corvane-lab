#!/usr/bin/env python3
"""Write domain.json: Corvane's Active Directory for Chapter 25, and
nordlast.json: the smaller domain of the practical lab. The same seed
always gives the same people, so your lab matches the book. The files
are loaded by seed-samba.py (containers) or seed-win.ps1 (Windows).
LAB ONLY: every password in them is published."""
import json
import random
import string

FIRST = """Anders Anne Arne Astrid Bente Berit Bjarne Camilla Dag Eirik
Elin Emma Erik Eva Finn Frida Geir Grete Guro Hanna Hans Harald Hege
Henrik Hilde Ida Inger Ivar Jan Jens Johan Julie Karin Kjell Knut Lene
Linda Liv Magnus Maja Maren Marius Mona Nora Odd Ola Per Petter Ragnhild
Randi Rolf Roy Rune Sara Silje Siv Solveig Stian Svein Terje Thea Tone
Tor Tove Trond Turid Unni Vidar Wenche Yngve Mina Omar Fatima Pawel Ewa
Ravi Anita Marek Jin Mei Carlos Lucia""".split()
LAST = """Aas Andersen Antonsen Arnesen Bakken Berge Birkeland Bye Dahl
Eilertsen Engen Fjeld Fredriksen Gundersen Haugland Heggen Helland
Holmen Iversen Jacobsen Jensen Johnsen Karlsen Knudsen Kristiansen Lie
Lund Lunde Martinsen Myhre Nygaard Olsen Pedersen Ruud Rasmussen Sande
Solheim Strandberg Sunde Svendsen Tangen Thorsen Tveit Ulriksen Vik
Wang Kowalski Nowak Sharma Hussain Garcia Chen""".split()
DEPTS = [("Dispatch", 28), ("Finance", 16), ("Sales", 24), ("HR", 7),
         ("Customer Support", 26), ("Warehouse 1", 34),
         ("Warehouse 2", 30), ("Warehouse 3", 26), ("Reporting", 5),
         ("Development", 9), ("IT", 9)]


def pw(rng):
    s = "".join(rng.choice(string.ascii_letters + string.digits)
                for _ in range(14))
    return s + "-7a"


def people(rng, depts, taken):
    out = []
    for dept, count in depts:
        n = 0
        while n < count:
            f, l = rng.choice(FIRST), rng.choice(LAST)
            sam = (f[0] + l).lower()
            if sam in taken:
                continue
            taken.add(sam)
            n += 1
            out.append(dict(sam=sam, first=f, last=l, dept=dept,
                            ou="Staff", password=pw(rng),
                            groups=[dept.replace(" ", "-")]))
    return out


def person(first, last, dept, title, **kw):
    d = dict(sam=(first[0] + last).lower(), first=first, last=last,
             dept=dept, title=title, ou="Staff",
             groups=[dept.replace(" ", "-")])
    d.update(kw)
    return d


def corvane():
    rng = random.Random(2027)
    named = [
        person("Ingrid", "Solberg", "Management", "CEO"),
        person("Helen", "Achterberg", "Management", "CFO",
               groups=["Management", "Finance"]),
        person("Daniel", "Okafor", "IT",
               "Head of Information Security"),
        person("Marta", "Lindqvist", "IT", "IT Operations Manager",
               groups=["IT", "Domain Admins"]),
        person("Sam", "Whitlow", "IT", "Warehouse Systems Engineer",
               groups=["IT", "App-Support"]),
        person("Priya", "Nandakumar", "Development", "Lead Developer"),
        person("Kristin", "Berg", "Dispatch", "Dispatcher"),
        person("Tomas", "Berg", "Customer Support", "Support Agent"),
        person("Aisha", "Rahman", "Customer Support", "Support Lead"),
        person("Lars", "Eide", "Reporting", "Analyst"),
        person("Kari", "Moen", "Reporting", "Analyst"),
        person("Ina", "Bakke", "Finance", "Accounts Payable Clerk",
               password="fjordTorsk+91-kaffe"),
        person("Nils", "Foss", "IT", "Systems Administrator",
               groups=["IT", "Server-Admins"]),
        person("Eline", "Haug", "IT", "Service Desk Lead",
               groups=["IT", "IT-Helpdesk"]),
        person("Jonas", "Lien", "IT", "Service Desk Technician",
               groups=["IT", "IT-Helpdesk"]),
        person("Oda", "Kvam", "IT", "Service Desk Technician",
               groups=["IT", "IT-Helpdesk"]),
    ]
    taken = {p["sam"] for p in named}
    for p in named:
        p.setdefault("password", pw(rng))
    staff = named + people(rng, DEPTS, taken)
    # Three people chose the season and the year.
    for sam in rng.sample([p["sam"] for p in staff
                           if p["dept"].startswith("Warehouse")], 2) \
            + rng.sample([p["sam"] for p in staff
                          if p["dept"] == "Sales"], 1):
        next(p for p in staff if p["sam"] == sam)["password"] = \
            "Spring2027!"
    # Fourteen people left, and nobody closed the account.
    for p in rng.sample([p for p in staff[len(named):]], 14):
        d = f"2025-{rng.randint(1, 9):02d}-{rng.randint(1, 28):02d}"
        p["last_logon"] = d
        p["pwd_set"] = f"2024-{rng.randint(1, 12):02d}-15"
    adm = [
        dict(sam="adm-mlindqvist", first="Marta", last="Lindqvist (admin)",
             groups=["Domain Admins"], pwd_set="2026-11-02"),
        dict(sam="adm-nfoss", first="Nils", last="Foss (admin)",
             groups=["Domain Admins"], pwd_set="2026-09-14"),
        dict(sam="adm-ostrand", first="Olav", last="Strand (contractor)",
             groups=["Domain Admins"], pwd_set="2024-08-05",
             last_logon="2024-11-27", never_expires=True),
        dict(sam="adm-tidewell", first="Tidewell", last="Support",
             groups=["Domain Admins"], pwd_set="2023-02-20",
             last_logon="2025-06-11", never_expires=True),
    ]
    svc = [
        dict(sam="svc-wms", first="WMS", last="service",
             desc="Tidewell WMS application pool",
             password="Tidewell2019!", groups=["App-Support"],
             spn=["http/wms.corp.corvane.example",
                  "MSSQLSvc/wms01.corp.corvane.example:1433"],
             pwd_set="2019-05-20", never_expires=True),
        dict(sam="svc-sql", first="SQL", last="service",
             desc="SQL Server on wms01", groups=[],
             spn=["MSSQLSvc/wms01.corp.corvane.example:14330"],
             pwd_set="2025-10-06", never_expires=True),
        dict(sam="svc-backup", first="Backup", last="service",
             desc="Backup agent on all servers",
             groups=["Domain Admins", "Backup Operators"],
             spn=["backup/bkp01.corp.corvane.example"],
             pwd_set="2021-03-08", never_expires=True),
        dict(sam="svc-print", first="Print", last="service",
             desc="Scan-to-folder on the office printers",
             password="Printer2021!", groups=[], no_preauth=True,
             spn=["scan/prn01.corp.corvane.example"],
             delegate_to=["cifs/file01.corp.corvane.example",
                          "cifs/file01"],
             pwd_set="2021-08-30", never_expires=True),
        dict(sam="svc-entra", first="Entra Connect", last="sync",
             desc="Directory sync to Microsoft Entra ID",
             groups=["Entra-Sync"], pwd_set="2022-04-11",
             never_expires=True),
        dict(sam="kiosk-wh1", first="Kiosk", last="Warehouse 1",
             desc="Shared kiosk login, pw Pallet-Kiosk-1 (do not change)",
             password="Pallet-Kiosk-1", groups=["Warehouse-1"],
             pwd_set="2023-10-02", never_expires=True),
    ]
    for p in adm:
        p.update(ou="Admins", dept="IT", password=pw(rng) + "Zz-" +
                 str(rng.randint(100, 999)))
    for p in svc:
        p.update(ou="Service Accounts", dept="IT")
        p.setdefault("password", pw(rng) + "Zz-" +
                     str(rng.randint(100, 999)))
    pt = [dict(sam="pt-audit", first="Penetration", last="Test",
               ou="Staff", dept="Dispatch", title="Test account",
               password="Audit-Halden-0414", groups=["Dispatch"],
               desc="Test account until 30 April 2027, see D. Okafor")]
    comps = []
    for i in range(1, 49):
        comps.append(dict(name=f"PC-{i:03d}", ou="Workstations",
                          os="Windows 11 Enterprise",
                          ver="10.0 (26200)"))
    for i in range(1, 5):
        comps.append(dict(name=f"LBL-PC{i:02d}", ou="Workstations",
                          os="Windows 11 Enterprise",
                          ver="10.0 (26100)"))
    comps[7].update(os="Windows 10 Enterprise", ver="10.0 (19045)")
    comps[21].update(os="Windows 10 Enterprise", ver="10.0 (19045)")
    for n, o, v, extra in [
            ("FILE01", None, None, {}),
            ("APP01", "Windows Server 2025 Datacenter",
             "10.0 (26100)", {}),
            ("TIME01", "Windows Server 2025 Datacenter",
             "10.0 (26100)", {}),
            ("WMS01", "Windows Server 2019 Standard", "10.0 (17763)",
             dict(unconstrained=True)),
            ("PRN01", "Windows Server 2019 Standard", "10.0 (17763)",
             {}),
            ("SQL02", "Windows Server 2012 R2 Standard",
             "6.3 (9600)", dict(last_logon="2025-02-03"))]:
        if o:
            comps.append(dict(name=n, ou="Servers", os=o, ver=v,
                              **extra))
    return dict(
        domain="corp.corvane.example", netbios="CORVANE",
        root="Corvane",
        ous=["Staff", "Admins", "Service Accounts", "Groups",
             "Workstations", "Servers"],
        groups=[dict(name=g) for g in
                ["Management", "Dispatch", "Finance", "Sales", "HR",
                 "Customer-Support", "Warehouse-1", "Warehouse-2",
                 "Warehouse-3", "Reporting", "Development", "IT"]] +
        [dict(name="IT-Helpdesk", desc="Service desk"),
         dict(name="Server-Admins",
              desc="Manage member servers and their policies"),
         dict(name="App-Support",
              desc="Application owners, incl. supplier accounts"),
         dict(name="Entra-Sync",
              desc="Directory sync service accounts")],
        users=staff + adm + svc + pt, computers=comps,
        acls=[dict(who="App-Support", right="WriteMembers",
                   on="group:Entra-Sync"),
              dict(who="Entra-Sync", right="GetChanges", on="domain"),
              dict(who="Entra-Sync", right="GetChangesAll", on="domain"),
              dict(who="IT-Helpdesk", right="GenericAll",
                   on="ou:Staff"),
              dict(who="Server-Admins", right="EditGPO",
                   on="gpo:Server Baseline")],
        gpos=[dict(name="Workstation Local Admin",
                   guid="{7A2C1D54-0B6E-4F39-9C11-5E8D3A60F201}", link=["Workstations"],
                   cpassword=dict(user="corvadmin",
                                  password="Halden-Lokal-13",
                                  changed="2013-09-17 08:12:44")),
              dict(name="Server Baseline",
                   guid="{2F9B6E13-84C7-4D2A-B0A5-91C3D7E4F602}",
                   link=["Servers", "Domain Controllers"]),
              dict(name="Map Drives",
                   guid="{C41E8A7B-3D52-4E90-A6F8-0B7D2C915E03}",
                   link=["Staff"])],
        logon_script=dict(name="map-drives.bat", lines=[
            "@echo off", "rem Corvane drive letters. Eline, 2016",
            r"net use S: \\FILE02\Common /persistent:no",
            r"net use T: \\file01\Templates$ /persistent:no"]),
        policy=dict(min_length=8, history=24, max_age=90, min_age=1,
                    complexity=True, lockout=0),
        krbtgt_set="2019-06-03")


def nordlast():
    rng = random.Random(81)
    named = [person("Sigrid", "Nordli", "Management", "Managing Director"),
             person("Torbjorn", "Ness", "IT", "IT and Facilities",
                    groups=["IT", "Domain Admins"]),
             person("Vera", "Holt", "Finance", "Bookkeeper")]
    taken = {p["sam"] for p in named}
    for p in named:
        p["password"] = pw(rng)
    staff = named + people(rng, [("Drivers", 22), ("Office", 9),
                                 ("Finance", 2)], taken)
    svc = [
        dict(sam="svc-fleet", first="Fleet", last="service",
             desc="FleetTrack web server",
             password="Nordlast2022", spn=[
                 "http/fleet.nordlast.example"],
             groups=["Fleet-Admins"], pwd_set="2022-02-14",
             never_expires=True),
        dict(sam="svc-tacho", first="Tachograph", last="import",
             desc="Reads driver cards", password="Tacho2020!",
             no_preauth=True, groups=[], pwd_set="2020-11-09",
             never_expires=True),
        dict(sam="svc-join", first="Domain", last="join",
             desc="Joins new PCs", groups=["Account Operators"],
             pwd_set="2020-01-20", never_expires=True),
    ]
    for p in svc:
        p.update(ou="Service", dept="IT")
        p.setdefault("password", pw(rng) + "Zz-514")
    pt = [dict(sam="pt-audit", first="Penetration", last="Test",
               ou="People", dept="Office", password="Audit-Nordlast-0415",
               groups=["Office"], title="Test account")]
    for p in staff:
        p["ou"] = "People"
    comps = [dict(name=f"NL-PC{i:02d}", ou="Computers NL",
                  os="Windows 11 Pro", ver="10.0 (26100)")
             for i in range(1, 13)]
    comps.append(dict(name="NL-FLEET", ou="Computers NL",
                      os="Windows Server 2016 Standard",
                      ver="10.0 (14393)", unconstrained=True))
    return dict(
        domain="nordlast.example", netbios="NORDLAST", root="Nordlast",
        ous=["People", "Service", "Groups", "Computers NL"],
        groups=[dict(name=g) for g in ["Management", "IT", "Finance",
                                       "Drivers", "Office"]] +
        [dict(name="Fleet-Admins", desc="FleetTrack administrators")],
        users=staff + svc + pt, computers=comps,
        acls=[dict(who="Fleet-Admins", right="WriteDacl", on="domain")],
        gpos=[dict(name="PC Settings",
                   guid="{9D3B5F20-7C18-4A64-8E2D-B6F1A0C47D04}", link=["Computers NL"])],
        logon_script=None,
        policy=dict(min_length=7, history=5, max_age=0, min_age=0,
                    complexity=True, lockout=0),
        krbtgt_set="2018-03-12")


for name, fn in (("domain.json", corvane), ("nordlast.json", nordlast)):
    d = fn()
    json.dump(d, open(name, "w"), indent=1, ensure_ascii=False)
    print(f"{name}: {len(d['users'])} users, "
          f"{len(d['computers'])} computers, {len(d['groups'])} groups")
