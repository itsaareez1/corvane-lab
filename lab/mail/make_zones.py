#!/usr/bin/env python3
"""Write the training zones. Run on the host after changing a record.
All names are fictional or answered only inside the lab. The records
under outlook.com and amazonses.com are stand-ins with lab addresses."""
import subprocess

HEAD = "$ORIGIN {d}.\n$TTL 5\n@ IN SOA ns.lab.test. host.lab.test. " \
       "( 1 60 60 600 5 )\n@ IN NS ns.lab.test.\n"


def key(name):
    der = subprocess.run(f"openssl rsa -in keys/{name}.key -pubout "
                         "-outform DER 2>/dev/null | base64", shell=True,
                         capture_output=True, text=True).stdout
    t = "v=DKIM1; k=rsa; p=" + "".join(der.split())
    return " ".join(f'"{t[i:i+250]}"' for i in range(0, len(t), 250))


def zone(folder, d, *records):
    with open(f"{folder}/{d}.zone", "w") as f:
        f.write(HEAD.format(d=d) + "\n".join(records) + "\n")


M365 = "spf.protection.outlook.com"
RUA = "rua=mailto:dmarc-reports@corvane.example"
COMMON = [
    "@ IN A 198.51.100.77",
    "@ IN MX 0 corvane-example.mail.protection.outlook.com.",
    '@ IN TXT "MS=ms48213377"',
    "selector1._domainkey IN CNAME selector1-corvane-example._domainkey"
    ".corvaneltd.onmicrosoft.com.",
    "www IN A 198.51.100.77",
    "portal IN A 203.0.113.10",
]
zone("zones", "corvane.example", *COMMON,
     f'@ IN TXT "v=spf1 include:{M365} include:amazonses.com '
     'include:_spf.harbourlight.example ~all"',
     f'_dmarc IN TXT "v=DMARC1; p=none; {RUA}"',
     f"crm2019._domainkey IN TXT {key('old-crm')}")
zone("zones-v2", "corvane.example", *COMMON,
     f'@ IN TXT "v=spf1 include:{M365} -all"',
     f'_dmarc IN TXT "v=DMARC1; p=reject; sp=reject; np=reject; {RUA}"',
     f"ses1._domainkey IN TXT {key('ses-corvane')}",
     'bounce IN TXT "v=spf1 include:amazonses.com -all"',
     'news IN TXT "v=spf1 include:_spf.harbourlight.example -all"',
     f"hl1._domainkey.news IN TXT {key('agency')}")
zone("zones", "corvane-logistics.example", "@ IN A 198.51.100.77")
zone("zones-v2", "corvane-logistics.example", "@ IN A 198.51.100.77",
     '@ IN TXT "v=spf1 -all"',
     f'_dmarc IN TXT "v=DMARC1; p=reject; {RUA}"')
zone("zones", "corvaneltd.onmicrosoft.com",
     f"selector1-corvane-example._domainkey IN TXT {key('m365')}")
zone("zones", "outlook.com",
     '@ IN TXT "v=spf1 include:spf.protection.outlook.com -all"',
     'spf.protection IN TXT "v=spf1 ip4:10.10.90.32/28 -all"',
     "corvane-example.mail.protection IN A 10.10.90.25")
zone("zones", "amazonses.com",
     '@ IN TXT "v=spf1 ip4:10.10.90.48/28 -all"',
     f"lab1._domainkey IN TXT {key('ses')}")
zone("zones", "harbourlight.example",
     "@ IN A 198.51.100.77", "@ IN MX 10 crm",
     "crm IN A 198.51.100.80",
     '_spf IN TXT "v=spf1 ip4:10.10.90.64/26 a:crm.harbourlight.example '
     'mx include:_spf.sendpost.example include:_spf.mailbarn.example '
     '~all"')
zone("zones", "sendpost.example",
     '_spf IN TXT "v=spf1 ip4:198.51.100.128/27 '
     'include:_eu.sendpost.example ~all"',
     '_eu IN TXT "v=spf1 ip4:198.51.100.160/27 ~all"')
zone("zones", "mailbarn.example",
     '_spf IN TXT "v=spf1 ip4:198.51.100.192/27 ~all"')
zone("zones", "nordlast.example",
     '@ IN TXT "v=spf1 ip4:10.10.90.200 -all"',
     '_dmarc IN TXT "v=DMARC1; p=quarantine"',
     f"mail1._domainkey IN TXT {key('nordlast')}")
zone("zones", "nordbank.example",
     '@ IN TXT "v=spf1 ip4:192.0.2.0/28 -all"',
     '_dmarc IN TXT "v=DMARC1; p=reject"')
zone("zones", "freemail.example",
     '@ IN TXT "v=spf1 ip4:10.10.90.200 -all"',
     '_dmarc IN TXT "v=DMARC1; p=none"')
zone("zones", "corvane-notice.example",
     '@ IN TXT "v=spf1 ip4:10.10.90.98/31 -all"',
     '_dmarc IN TXT "v=DMARC1; p=reject"',
     "desk IN A 10.10.90.99")
# Range Challenge 27
zone("zones", "frostline.example",
     '@ IN TXT "v=spf1 ip4:10.10.90.32/28 '
     'include:_spf.harbourlight.example ~all"',
     '_dmarc IN TXT "v=DMARC1; p=none; rua=mailto:it@frostline.example"',
     f"fl1._domainkey IN TXT {key('frostline')}")
zone("zones", "frostline-invoices.example",
     '@ IN TXT "v=spf1 ip4:10.10.90.98 -all"',
     '_dmarc IN TXT "v=DMARC1; p=reject"')
zone("zones", "billing.example",
     '@ IN TXT "v=spf1 ip4:10.10.90.96 -all"')
