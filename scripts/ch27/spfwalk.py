#!/usr/bin/env python3
"""Follow a domain's SPF record through its includes, and count the
DNS questions a receiving server has to ask. The limit is 10
(RFC 7208, section 4.6.4)."""
import subprocess
import sys


def dig(name, kind):
    out = subprocess.run(["dig", "+short", name, kind],
                         capture_output=True, text=True).stdout
    return [x.replace('" "', "").strip('"') for x in out.splitlines()]


def walk(domain, depth=0):
    global asked
    rec = [t for t in dig(domain, "TXT") if t.startswith("v=spf1")]
    print("  " * depth + domain + ("" if rec else ": NO SPF RECORD"))
    for term in (rec[0].split()[1:] if rec else []):
        bare = term.lstrip("+-~?")
        name = bare.split(":")[0].split("/")[0].split("=")[0]
        if name in ("include", "a", "mx", "ptr", "exists", "redirect"):
            asked += 1
            print("  " * depth + f"  {term}   [question {asked}]")
            if name in ("include", "redirect"):
                walk(bare.split(":" if name == "include" else "=")[1],
                     depth + 2)
        else:
            print("  " * depth + f"  {term}")


asked = 0
walk(sys.argv[1])
print(f"\nDNS questions: {asked} of 10 allowed")
