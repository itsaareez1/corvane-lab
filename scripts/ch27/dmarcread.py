#!/usr/bin/env python3
"""Add up DMARC aggregate reports: who sends as our domain?"""
import collections
import sys
import xml.etree.ElementTree as ET

total = collections.Counter()
how = {}
for path in sys.argv[1:]:
    for rec in ET.parse(path).getroot().iter("record"):
        ip = rec.findtext("row/source_ip")
        total[ip] += int(rec.findtext("row/count"))
        ev = "row/policy_evaluated/"
        signed = [d.findtext("domain") for d in rec.iter("dkim")
                  if d.findtext("result") == "pass"]
        spf = rec.find("auth_results/spf")
        how[ip] = (rec.findtext(ev + "spf"), rec.findtext(ev + "dkim"),
                   signed[0] if signed else "-",
                   spf.findtext("domain"))
print(f"{'Source':<13}{'Mails':>6}  {'SPF':<6}{'DKIM':<6}{'DMARC':<7}"
      f"{'Signed by':<17}SPF domain")
for ip, n in total.most_common():
    spf, dkim, signer, dom = how[ip]
    ok = "pass" if "pass" in (spf, dkim) else "FAIL"
    print(f"{ip:<13}{n:>6}  {spf:<6}{dkim:<6}{ok:<7}{signer:<17}{dom}")
bad = sum(n for ip, n in total.items() if "pass" not in how[ip][:2])
print(f"\n{sum(total.values())} mails; {bad} would be stopped by p=reject")
