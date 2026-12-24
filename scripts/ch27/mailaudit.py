#!/usr/bin/env python3
"""Compare a domain's mail records with Corvane's Email Standard.
  mailaudit.py DOMAIN [SELECTOR ...]"""
import subprocess
import sys
import textwrap


def txt(name, start):
    out = subprocess.run(["dig", "+short", name, "TXT"],
                         capture_output=True, text=True).stdout
    for x in out.splitlines():
        x = x.replace('" "', "").strip('"')
        if x.startswith(start):
            return x
    return ""


def bits(record):
    """Length of the public key in a DKIM record."""
    pem = ("-----BEGIN PUBLIC KEY-----\n" + record.split("p=")[1]
           + "\n-----END PUBLIC KEY-----\n")
    pem = "\n".join(y for x in pem.splitlines()
                    for y in textwrap.wrap(x, 64)) + "\n"
    out = subprocess.run(["openssl", "pkey", "-pubin", "-noout",
                          "-text"], input=pem, capture_output=True,
                         text=True).stdout
    return int(out.split("(")[1].split(" bit")[0])


def line(rule, ok, what):
    print(f"{rule}  {'ok  ' if ok else 'FAIL'}  {what}")


domain, selectors = sys.argv[1], sys.argv[2:]
spf = txt(domain, "v=spf1")
line("E01", spf.endswith("-all"),
     "SPF ends in " + (spf.split()[-1] if spf else "nothing: no record"))
for s in selectors:
    key = txt(f"{s}._domainkey.{domain}", "v=DKIM1")
    n = bits(key) if key else 0
    line("E02", n >= 2048,
         f"DKIM key {s}: {n} bits" if n else f"DKIM key {s}: none")
dmarc = txt("_dmarc." + domain, "v=DMARC1")
tag = dict(p.strip().split("=", 1) for p in dmarc.split(";") if "=" in p)
line("E03", tag.get("p") in ("quarantine", "reject"),
     f"DMARC policy: {tag.get('p', 'no record')}")
line("E04", "rua" in tag, f"DMARC reports to: {tag.get('rua', 'nobody')}")
sub = tag.get("np") or tag.get("sp") or tag.get("p")
line("E05", sub in ("quarantine", "reject"),
     f"Names that don't exist: {sub or 'no policy'}")
sts = txt("_mta-sts." + domain, "v=STSv1")
line("E06", bool(sts), "MTA-STS: " + ("published" if sts else "none"))
