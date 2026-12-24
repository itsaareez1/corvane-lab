#!/usr/bin/env python3
"""Load a domain file (domain.json or nordlast.json) into a new Samba
Active Directory. The container runs it once, on the domain controller,
after Samba has started. LAB ONLY: it sets published passwords and
builds weaknesses on purpose."""
import json
import os
import subprocess
import sys
import time

import ldb
from samba import dsdb
from samba.auth import system_session
from samba.dcerpc import security
from samba.ndr import ndr_pack, ndr_unpack
from samba.param import LoadParm
from samba.samdb import SamDB

d = json.load(open(sys.argv[1]))
ADMIN_PW = sys.argv[2]
lp = LoadParm()
lp.load_default()
sam = SamDB(url="/var/lib/samba/private/sam.ldb",
            session_info=system_session(), lp=lp)
BASE = str(sam.domain_dn())
ROOT = f"OU={d['root']},{BASE}"
DOM = d["domain"]
SID = security.dom_sid(sam.get_domain_sid())


def ou(name):
    return f"OU={name},{ROOT}"


def filetime(day):
    t = time.strptime(day + " 08:30", "%Y-%m-%d %H:%M")
    import calendar
    return str((calendar.timegm(t) + 11644473600) * 10**7)


def change(dn, **attrs):
    m = ldb.Message(ldb.Dn(sam, str(dn)))
    for k, v in attrs.items():
        m[k] = ldb.MessageElement(v, ldb.FLAG_MOD_REPLACE, k)
    sam.modify(m)


def tool(*args, **kw):
    r = subprocess.run(["samba-tool", *args], capture_output=True,
                       text=True, **kw)
    if r.returncode:
        sys.exit(f"samba-tool {' '.join(args[:3])}: {r.stderr}")
    return r.stdout


def dn_of(sam_name):
    r = sam.search(BASE, expression=f"(sAMAccountName={sam_name})",
                   attrs=["objectSid"])
    return r[0].dn, str(ndr_unpack(security.dom_sid,
                                   r[0]["objectSid"][0]))


sam.create_ou(ROOT)
for o in d["ous"]:
    sam.create_ou(ou(o))
for g in d["groups"]:
    sam.newgroup(g["name"], groupou=f"OU=Groups,OU={d['root']}",
                 description=g.get("desc"))

raw = {}          # attributes only the raw database lets us set
members = {}
for u in d["users"]:
    sam.newuser(u["sam"], u["password"],
                userou=f"OU={u['ou']},OU={d['root']}",
                surname=u["last"], givenname=u["first"],
                jobtitle=u.get("title"), department=u.get("dept"),
                description=u.get("desc"), useusernameascn=False)
    dn, _ = dn_of(u["sam"])
    uac = dsdb.UF_NORMAL_ACCOUNT
    if u.get("never_expires"):
        uac |= dsdb.UF_DONT_EXPIRE_PASSWD
    if u.get("no_preauth"):
        uac |= dsdb.UF_DONT_REQUIRE_PREAUTH
    if u.get("delegate_to"):
        uac |= dsdb.UF_TRUSTED_TO_AUTHENTICATE_FOR_DELEGATION
        change(dn, **{"msDS-AllowedToDelegateTo": u["delegate_to"]})
    change(dn, userAccountControl=str(uac))
    if u.get("spn"):
        change(dn, servicePrincipalName=u["spn"])
    for g in u["groups"]:
        members.setdefault(g, []).append(u["sam"])
    raw[str(dn)] = {}
    if u.get("pwd_set"):
        raw[str(dn)]["pwdLastSet"] = filetime(u["pwd_set"])
    raw[str(dn)]["lastLogonTimestamp"] = filetime(
        u.get("last_logon", "2027-04-09"))
for g, who in members.items():
    sam.add_remove_group_members(g, who, add_members_operation=True)

for c in d["computers"]:
    host = f"{c['name'].lower()}.{DOM}"
    sam.newcomputer(c["name"], computerou=f"OU={c['ou']},"
                    f"OU={d['root']}",
                    service_principal_name_list=[
                        f"HOST/{host}", f"HOST/{c['name']}"])
    dn, _ = dn_of(c["name"] + "$")
    change(dn, operatingSystem=c["os"], operatingSystemVersion=c["ver"])
    change(dn, dNSHostName=host)
    uac = dsdb.UF_WORKSTATION_TRUST_ACCOUNT
    if c.get("unconstrained"):
        uac |= dsdb.UF_TRUSTED_FOR_DELEGATION
    change(dn, userAccountControl=str(uac))
    raw[str(dn)] = {"lastLogonTimestamp": filetime(
        c.get("last_logon", "2027-04-12"))}

gpo = {}
for g in d["gpos"]:
    guid = gpo[g["name"]] = g["guid"]
    path = f"/var/lib/samba/sysvol/{DOM}/Policies/{guid}"
    for sub in ("Machine", "User"):
        os.makedirs(f"{path}/{sub}")
    open(path + "/GPT.INI", "w").write(
        "[General]\r\nVersion=1\r\ndisplayName=" + g["name"] + "\r\n")
    dn = f"CN={guid},CN=Policies,CN=System,{BASE}"
    sam.add({"dn": dn, "objectClass": "groupPolicyContainer",
             "displayName": g["name"], "flags": "0",
             "versionNumber": "1", "gPCFunctionalityVersion": "2",
             "gPCFileSysPath": f"\\\\{DOM}\\sysvol\\{DOM}\\Policies"
                               f"\\{guid}"})
    for sub in ("Machine", "User"):
        sam.add({"dn": f"CN={sub},{dn}", "objectClass": "container"})
    for l in g["link"]:
        dest = (f"OU={l},{BASE}" if l == "Domain Controllers"
                else ou(l))
        old = sam.search(dest, scope=ldb.SCOPE_BASE,
                         attrs=["gPLink"])[0].get("gPLink", idx=0)
        change(dest, gPLink=f"[LDAP://{dn.lower()};0]"
               + (old.decode() if old else ""))
    if g.get("cpassword"):
        # Group Policy Preferences, as Windows Server 2008 R2 wrote
        # them: AES-256 with the key Microsoft published.
        c = g["cpassword"]
        key = ("4e9906e8fcb66cc9faf49310620ffee8"
               "f496e806cc057990209b09a433b66c1b")
        enc = subprocess.run(
            ["openssl", "enc", "-aes-256-cbc", "-K", key, "-iv",
             "0" * 32, "-base64", "-A"], capture_output=True,
            input=c["password"].encode("utf-16-le")).stdout.decode()
        folder = path + "/Machine/Preferences/Groups"
        os.makedirs(folder)
        open(folder + "/Groups.xml", "w").write(
            '<?xml version="1.0" encoding="utf-8"?>\r\n'
            '<Groups clsid="{3125E937-EB16-4b4c-9934-544FC6D24D26}">'
            '<User clsid="{DF5F1855-51E5-4d24-8B1A-D9BDE98BA1D1}" '
            f'name="{c["user"]}" image="2" changed="{c["changed"]}" '
            'uid="{6B1F3C52-9E0D-4C7A-8F1B-2D5A7E9C4B10}">'
            '<Properties action="U" newName="" fullName="" '
            f'description="" cpassword="{enc.rstrip("=")}" '
            'changeLogon="0" noChange="0" neverExpires="1" '
            f'acctDisabled="0" userName="{c["user"]}"/></User>'
            '</Groups>\r\n')
if d.get("logon_script"):
    s = d["logon_script"]
    open(f"/var/lib/samba/sysvol/{DOM}/scripts/{s['name']}",
         "w").write("\r\n".join(s["lines"]) + "\r\n")

RIGHTS = {
    "WriteMembers":
        "(OA;;WP;bf9679c0-0de6-11d0-a285-00aa003049e2;;{sid})",
    "GetChanges":
        "(OA;;CR;1131f6aa-9c07-11d1-f79f-00c04fc2dcd2;;{sid})",
    "GetChangesAll":
        "(OA;;CR;1131f6ad-9c07-11d1-f79f-00c04fc2dcd2;;{sid})",
    "GenericAll": "(A;CI;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;{sid})",
    "WriteDacl": "(A;;RCWD;;;{sid})",
    "EditGPO": "(A;CI;CCDCLCRPWPLORC;;;{sid})",
}
for a in d["acls"]:
    kind, _, name = a["on"].partition(":")
    target = {"domain": lambda: BASE,
              "group": lambda: str(dn_of(name)[0]),
              "ou": lambda: ou(name),
              "gpo": lambda: f"CN={gpo[name]},CN=Policies,CN=System,"
                             f"{BASE}"}[kind]()
    ace = RIGHTS[a["right"]].format(sid=dn_of(a["who"])[1])
    tool("dsacl", "set", "-H", "/var/lib/samba/private/sam.ldb",
         f"--objectdn={target}", f"--sddl={ace}")

# Windows copies AdminSDHolder's permissions to every account and
# group in a protected group once an hour, and stops them inheriting.
# Samba doesn't, so do it once here.
holder = sam.search(f"CN=AdminSDHolder,CN=System,{BASE}",
                    scope=ldb.SCOPE_BASE,
                    attrs=["nTSecurityDescriptor"])[0]
sd = ndr_unpack(security.descriptor, holder["nTSecurityDescriptor"][0])
sd.type |= security.SEC_DESC_DACL_PROTECTED
PROTECTED = ["Domain Admins", "Enterprise Admins", "Schema Admins",
             "Administrators", "Account Operators", "Backup Operators",
             "Server Operators", "Print Operators", "Replicator",
             "Domain Controllers"]
done = {str(dn_of("krbtgt")[0])}
for g in PROTECTED:
    gdn = str(dn_of(g)[0])
    done.add(gdn)
    done |= {str(m.dn) for m in sam.search(BASE, expression=(
        "(&(objectCategory=person)"
        f"(memberOf:1.2.840.113556.1.4.1941:={gdn}))"), attrs=[])}
for dn in done:
    m = ldb.Message(ldb.Dn(sam, dn))
    m["sd"] = ldb.MessageElement(ndr_pack(sd), ldb.FLAG_MOD_REPLACE,
                                 "nTSecurityDescriptor")
    m["adminCount"] = ldb.MessageElement("1", ldb.FLAG_MOD_REPLACE,
                                         "adminCount")
    sam.modify(m, ["sd_flags:1:4"])

p = d["policy"]
tool("domain", "passwordsettings", "set",
     f"--min-pwd-length={p['min_length']}",
     f"--history-length={p['history']}",
     f"--max-pwd-age={p['max_age']}", f"--min-pwd-age={p['min_age']}",
     f"--complexity={'on' if p['complexity'] else 'off'}",
     f"--account-lockout-threshold={p['lockout']}")
tool("ntacl", "sysvolreset")

# Dates that Active Directory sets itself can only be changed in the
# database file. That's fine for a lab, and never for a real domain.
raw[f"CN=krbtgt,CN=Users,{BASE}"] = {
    "pwdLastSet": filetime(d["krbtgt_set"])}
part = f"/var/lib/samba/private/sam.ldb.d/{BASE.upper()}.ldb"
files = os.listdir("/var/lib/samba/private/sam.ldb.d")
part = next(f"/var/lib/samba/private/sam.ldb.d/{f}" for f in files
            if f.upper() == f"{BASE.upper()}.LDB")
db = ldb.Ldb(part)
db.transaction_start()
for dn, attrs in raw.items():
    m = ldb.Message(ldb.Dn(db, dn))
    for k, v in attrs.items():
        m[k] = ldb.MessageElement(v, ldb.FLAG_MOD_REPLACE, k)
    if attrs:
        db.modify(m)
db.transaction_commit()
print(f"{DOM}: {len(d['users'])} users, {len(d['computers'])} "
      "computers loaded")
