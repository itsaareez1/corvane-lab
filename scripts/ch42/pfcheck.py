#!/usr/bin/env python3
"""pfcheck.py DIR: is this portfolio fit to publish?

Reads the files as they are now. It doesn't read Git's history: use
gitleaks for that. It checks that there is a README with a contact
and a licence, that every write-up says whose system it was and why
it may be published, and that no file holds a name from
never-name.txt, an address outside the ranges kept for documentation
and private networks, a link to a host that isn't on public-ok.txt,
or something shaped like a secret.
"""
import ipaddress
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NEED = ["Permission", "Summary", "Steps", "Fix", "What I learned"]
SAFE = [ipaddress.ip_network(n) for n in (
    "192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "10.0.0.0/8",
    "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8", "169.254.0.0/16",
    "100.64.0.0/10", "0.0.0.0/32")]
TLD = (".example", ".test", ".invalid", ".localhost", ".local")
SECRET = [
    ("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("a token", re.compile(r"\b(ghp|gho|glpat|xox[bp])[-_]\w{20,}")),
    ("an access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("a password", re.compile(
        r"(?i)\b(password|passwd|secret|token)\s*[:=]\s*\S{6,}"))]
IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
WORDS = re.compile(r"(?i)\b(client|customer|employer|internship)\b")


def lines_of(name):
    path = os.path.join(HERE, name)
    return [x.strip() for x in open(path)
            if x.strip() and not x.startswith("#")]


def main():
    root = sys.argv[1]
    names, hosts = lines_of("never-name.txt"), lines_of("public-ok.txt")
    bad = []
    readme = os.path.join(root, "README.md")
    if not os.path.exists(readme):
        bad.append("README.md: missing")
    else:
        text = open(readme).read()
        if len(text.split()) < 60:
            bad.append("README.md: under 60 words; say who you are "
                       "and what is here")
        if not re.search(r"(?i)contact|reach me|@", text):
            bad.append("README.md: no way to reach you")
    if not any(os.path.exists(os.path.join(root, n))
               for n in ("LICENSE", "LICENSE.md", "LICENSE.txt")):
        bad.append("LICENSE: missing; say what others may do with it")
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in sorted(files):
            path = os.path.join(folder, f)
            rel = os.path.relpath(path, root)
            try:
                text = open(path).read()
            except UnicodeDecodeError:
                continue
            heads = re.findall(r"(?m)^## +(.+?)\s*$", text)
            writeup = rel.startswith("writeups") and rel.endswith(".md")
            if writeup:
                for h in NEED:
                    if h not in heads:
                        bad.append(f"{rel}: no section '{h}'")
            for n, line in enumerate(text.split("\n"), 1):
                for name in names:
                    if name.lower() in line.lower():
                        bad.append(f"{rel}:{n}: names '{name}'")
                for ip in IP.findall(line):
                    try:
                        a = ipaddress.ip_address(ip)
                    except ValueError:
                        continue
                    if not any(a in net for net in SAFE):
                        bad.append(f"{rel}:{n}: {ip} is somebody's "
                                   "real address")
                for h in re.findall(r"https?://([\w.-]+)", line):
                    if not h.endswith(TLD) and h not in hosts:
                        bad.append(f"{rel}:{n}: link to {h}; yours to "
                                   "publish?")
                for what, pat in SECRET:
                    if pat.search(line) and "YOUR" not in line:
                        bad.append(f"{rel}:{n}: looks like {what}")
                if re.search(r"\b(NAME|YEAR)\b|your-domain", line) \
                        and f != "TEMPLATE.md":
                    bad.append(f"{rel}:{n}: a placeholder is still "
                               "there")
                if writeup and "Permission" not in heads and \
                        WORDS.search(line):
                    w = WORDS.search(line).group(1).lower()
                    bad.append(f"{rel}:{n}: says '{w}'. Whose system?")
    for b in bad:
        print(b)
    print("Fit to publish, as far as a script can tell." if not bad
          else f"{len(bad)} to look at.")
    sys.exit(1 if bad else 0)


main()
