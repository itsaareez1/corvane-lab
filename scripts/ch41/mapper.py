"""mapper.py: from the register of findings to controls.

The register is Chapter 40's (../ch40). A finding gets controls from
rules.tsv (its cause, its supplier flag, words in its title), and then
from by-hand.tsv, where a person has corrected the rules' guess.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "..", "ch40"))
import reg  # noqa: E402

CLOSED = reg.CLOSED
SEV = reg.SEV
KINDS = ("iso", "pci", "csf")


def rows(name):
    for line in open(os.path.join(HERE, name)):
        if line.strip() and not line.startswith("#"):
            yield line.rstrip("\n").split("\t")


def controls(kind):
    name = {"iso": "iso-annex-a.tsv", "pci": "pci-dss.tsv",
            "csf": "csf2.tsv", "ssr": "ssr.tsv"}[kind]
    return {r[0]: r for r in rows(name)}


def order(kind):
    return list(controls(kind))


def scope():
    return {c: (s, why) for c, s, why in rows("pci-scope.tsv")}


def load(hand="by-hand.tsv"):
    """Every finding, with f['iso'], f['pci'], f['csf'] (lists in the
    standard's order), f['scope'], f['how'] and f['why']."""
    findings, names = reg.load()
    rules = [r + [""] * (5 - len(r)) for r in rows("rules.tsv")]
    byhand = {}
    if hand and os.path.exists(os.path.join(HERE, hand)):
        for r in rows(hand):
            r += [""] * (5 - len(r))
            byhand[r[0]] = r[1:5]
    sc = scope()
    for f in findings:
        got = {k: set() for k in KINDS}
        fired = []
        for kind, key, iso, pci, csf in rules:
            hit = (kind == "cause" and key == f["cause"]) or \
                (kind == "supplier" and f["supplier"]) or \
                (kind == "word" and re.search(key, f["title"]))
            if hit:
                fired.append(f"{kind} {key[:24]}")
                for k, v in zip(KINDS, (iso, pci, csf)):
                    got[k] |= set(v.split())
        f["how"], f["why"], f["rules"] = "rule", "", fired
        if f["id"] in byhand:
            f["how"] = "hand"
            for k, v in zip(KINDS, byhand[f["id"]][:3]):
                if v == "-":
                    got[k] = set()
                elif v.startswith("+"):
                    got[k] |= set(v[1:].split())
                elif v != "=":
                    got[k] = set(v.split())
            f["why"] = byhand[f["id"]][3]
        f["scope"], f["scope_why"] = sc.get(
            f["id"], sc[str(f["chapter"])])
        if f["scope"] == "out":
            got["pci"] = set()
        for k in KINDS:
            known = order(k)
            bad = got[k] - set(known)
            if bad:
                sys.exit(f"{f['id']}: unknown {k} control "
                         f"{sorted(bad)}")
            f[k] = [c for c in known if c in got[k]]
    return findings, names


def worst(fs):
    for s in SEV:
        if any(f["severity"] == s for f in fs):
            return s
    return "-"
