#!/usr/bin/env python3
"""mailauth.py FILE NAME...: who may send mail as these names?

FILE is an export of TXT records. For each NAME it finds the SPF
record and the DMARC policy that applies: the name's own record, or
the organization's with its "sp" tag for subdomains. It judges the
result as a receiving mail server would.
"""
import re
import sys

txt = {}
for line in open(sys.argv[1]):
    m = re.match(r'(\S+?)\.\s+\d+\s+IN\s+TXT\s+"(.*)"', line)
    if m:
        txt[m.group(1)] = m.group(2)
ORG = "corvane.example"
for name in sys.argv[2:]:
    spf = txt.get(name, "")
    end = (re.search(r"([-~?+])all", spf) or [None, "none"])[1]
    own = txt.get("_dmarc." + name)
    if own:
        pol, src = re.search(r"p=(\w+)", own)[1], "its own record"
    else:
        org = txt.get("_dmarc." + ORG, "")
        if name == ORG:
            pol = re.search(r"\bp=(\w+)", org)[1]
            src = "its own record"
        else:
            sp = re.search(r"sp=(\w+)", org)
            pol = sp[1] if sp else re.search(r"\bp=(\w+)", org)[1]
            src = "the organization's sp tag" if sp else \
                "the organization's policy"
    spfword = {"-": "others fail", "~": "others soft-fail",
               "none": "no SPF record", "?": "neutral",
               "+": "anyone passes"}[end]
    verdict = "forged mail is refused" if pol == "reject" else \
        "forged mail is put aside" if pol == "quarantine" else \
        "FORGED MAIL IS DELIVERED"
    print(f"{name}\n  SPF:   {spfword}\n  DMARC: {pol}, from {src}\n"
          f"  so:    {verdict}")
