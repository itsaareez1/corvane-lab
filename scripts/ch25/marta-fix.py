#!/usr/bin/env python3
"""Marta's change CHG-0455: bring Corvane's domain up to the Directory
Standard. Runs on dc01 (Samba). Each step says which requirement it
meets, and marta-fix.ps1 does the same on Windows. LAB ONLY: new
passwords are random and thrown away."""
import datetime as dt
import glob
import os
import re
import secrets

import ldb
from samba import dsdb
from samba.auth import system_session
from samba.dcerpc import security
from samba.ndr import ndr_pack, ndr_unpack
from samba.param import LoadParm
from samba.samdb import SamDB

TODAY = dt.date(2027, 4, 14)
SYSVOL = "/var/lib/samba/sysvol/corp.corvane.example/Policies"
lp = LoadParm()
lp.load("/etc/samba/smb.conf")
lp.set("log level", "0")
sam = SamDB(url="/var/lib/samba/private/sam.ldb",
            session_info=system_session(), lp=lp)
BASE = str(sam.domain_dn())


def get(flt, *attrs):
    return sam.search(BASE, expression=flt, attrs=list(attrs))


def one(name, *attrs):
    return get(f"(sAMAccountName={name})", *attrs)[0]


def put(dn, controls=(), **attrs):
    m = ldb.Message(ldb.Dn(sam, str(dn)))
    for k, v in attrs.items():
        m[k] = ldb.MessageElement(v, ldb.FLAG_MOD_REPLACE, k)
    sam.modify(m, list(controls))


def flags(name, clear=0, add=0):
    e = one(name, "userAccountControl")
    old = int(e["userAccountControl"][0])
    put(e.dn, userAccountControl=str(old & ~clear | add))


def drop(dn, who):
    """Take every entry for one account off an object's access list."""
    e = sam.search(dn, scope=ldb.SCOPE_BASE,
                   attrs=["nTSecurityDescriptor"])[0]
    sd = ndr_unpack(security.descriptor, e["nTSecurityDescriptor"][0])
    domain = security.dom_sid(sam.get_domain_sid())
    text = re.sub(rf"\([^()]*;{who}\)", "", sd.as_sddl(domain))
    sd = security.descriptor.from_sddl(text, domain)
    put(dn, ["sd_flags:1:4"], nTSecurityDescriptor=ndr_pack(sd))


def sid(name):
    return ndr_unpack(security.dom_sid, one(name, "objectSid")
                      ["objectSid"][0])


# D01, D02: fewer Domain Admins, and only named administrators.
sam.add_remove_group_members(
    "Domain Admins", ["mlindqvist", "adm-ostrand", "adm-tidewell",
                      "svc-backup"], add_members_operation=False)
# D03
sam.add_remove_group_members(
    "Protected Users", ["adm-mlindqvist", "adm-nfoss"],
    add_members_operation=True)
# D05: disable what nobody has used for 180 days, SQL02 included.
for e in get("(lastLogonTimestamp=*)", "lastLogonTimestamp",
             "sAMAccountName"):
    t = int(e["lastLogonTimestamp"][0])
    used = dt.date(1601, 1, 1) + dt.timedelta(
        seconds=t // 10**7) if t else None
    if used and (TODAY - used).days > 180:
        flags(str(e["sAMAccountName"]), add=dsdb.UF_ACCOUNTDISABLE)
# D06: new service passwords. Only the servers that use them know them.
for n in ("svc-wms", "svc-sql", "svc-backup", "svc-print",
          "svc-entra", "kiosk-wh1"):
    sam.setpassword(f"(sAMAccountName={n})",
                    secrets.token_urlsafe(24) + "-Aa1")
# D07, D12: svc-print logs on normally, and may pass on only the
# users who logged on to it with Kerberos.
flags("svc-print", clear=dsdb.UF_DONT_REQUIRE_PREAUTH
      | dsdb.UF_TRUSTED_TO_AUTHENTICATE_FOR_DELEGATION)
# D08
put(one("kiosk-wh1").dn, description="Shared kiosk login, Warehouse 1")
# D09, D10, D13
put(BASE, minPwdLength="14", lockoutThreshold="10",
    lockoutDuration=str(-15 * 60 * 10**7),
    lockOutObservationWindow=str(-15 * 60 * 10**7),
    **{"ms-DS-MachineAccountQuota": "0"})
# D11
flags("WMS01$", clear=dsdb.UF_TRUSTED_FOR_DELEGATION)
# D14: Entra-Sync has to replicate passwords, so it's Tier 0 now, and
# gets the same access list as the Domain Admins group.
top = sam.search(one("Domain Admins").dn, scope=ldb.SCOPE_BASE,
                 attrs=["nTSecurityDescriptor"])[0]
put(one("Entra-Sync").dn, ["sd_flags:1:4"],
    nTSecurityDescriptor=top["nTSecurityDescriptor"][0])
# D15: Server-Admins get their own policy, for member servers only.
who = sid("Server-Admins")
for p in get("(displayName=Server Baseline)"):
    drop(str(p.dn), who)
# D16
for f in glob.glob(SYSVOL + "/*/Machine/Preferences/Groups/*.xml"):
    os.remove(f)
# D17: the two old PCs are reinstalled under new names.
for n in ("PC-008$", "PC-022$"):
    flags(n, add=dsdb.UF_ACCOUNTDISABLE)
# D04: last, once everything else works. The second change comes a day
# later, so that tickets made with the old key have run out.
sam.setpassword("(sAMAccountName=krbtgt)",
                secrets.token_urlsafe(48) + "-Aa1")
print("CHG-0455 done")
