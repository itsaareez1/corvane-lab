#!/usr/bin/env python3
"""feeds.py: which kinds of log lines reach the SIEM, from which server?
A rule can only fire on lines that arrive."""
import re

from siem import rows

KINDS = [("session", r"sshd\S*: pam_unix\(sshd:session\): session opened"),
         ("login", r"sshd\S*: Accepted "),
         ("failed", r"sshd\S*: Failed "),
         ("program", r"exec: "),
         ("file", r"files: ")]
seen = {}
for e in rows("log"):
    line = f"{e['app']}: {e['text']}"
    for name, pat in KINDS:
        if re.match(pat, line):
            seen[e["host"], name] = True
print(f"{'':<8}" + "".join(f"{k:<9}" for k, _ in KINDS))
for h in ("jump01", "file01", "bkp01"):
    print(f"{h:<8}" + "".join(
        f"{'yes' if seen.get((h, k)) else '-':<9}" for k, _ in KINDS))
