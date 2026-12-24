#!/usr/bin/env python3
"""Who controls whom: list the chains of permissions and memberships
that end at Tier 0 (the domain, its controllers and its admins). It
only reads the directory, as adcheck.py does, and changes nothing.

Usage: python3 adpaths.py DC USER@DOMAIN [--from ACCOUNT]
Without --from it counts the enabled accounts at the start of a chain
and names the links that every chain depends on."""
import argparse
import collections
import datetime as dt
import os
import re

import ldap3

from adcheck import ACCOUNT, DISABLED, Domain

GOAL = "TIER 0"


def build(d):
    """edges[a] = {b: why}: whoever controls a also controls b."""
    edges = collections.defaultdict(dict)
    group = d.find("(objectClass=group)",
                   ["sAMAccountName", "member"])
    user = d.find("(&(objectCategory=person)(objectClass=user))",
                  ACCOUNT)
    by_dn = {e["dn"]: e["sAMAccountName"] for e in group + user}
    for g in group:
        for m in g.get("member") or []:
            if m in by_dn:
                edges[by_dn[m]][g["sAMAccountName"]] = "is a member of"
    for e in group + user:
        if e.flag(DISABLED) if e["userAccountControl"] else False:
            continue
        for who, right in d.rights(e["dn"]):
            edges[who].setdefault(e["sAMAccountName"],
                                  f"has '{right}' on")
    for who, right in d.rights(d.base):
        if right != "replicate changes":
            edges[who][GOAL] = f"can {right} of the domain's secrets" \
                if "replicate" in right else f"has '{right}' on the domain"
    ou = "OU=Domain Controllers," + d.base
    link = d.find("(objectClass=*)", ["gPLink"], ldap3.BASE, ou)[0]
    for g in re.findall(r"LDAP://([^;]+);", link["gPLink"] or "", re.I):
        p = d.find("(objectClass=*)", ["displayName"], ldap3.BASE, g)[0]
        for who, _ in d.rights(g):
            edges[who][GOAL] = (f"can edit '{p['displayName']}', which "
                                "applies to domain controllers")
    for top in (*d.tier0, "Domain Admins", "Enterprise Admins", "Administrators",
                "Backup Operators", "Account Operators",
                "Server Operators"):
        edges[top][GOAL] = "is Tier 0 by design"
    enabled = {e["sAMAccountName"] for e in user
               if not e.flag(DISABLED)}
    return edges, enabled


def chain(edges, start):
    """The shortest chain from start to Tier 0, or None."""
    prev, queue = {start: None}, collections.deque([start])
    while queue:
        a = queue.popleft()
        if a == GOAL:
            out = []
            while prev[a] is not None:
                out.append((prev[a], edges[prev[a]][a], a))
                a = prev[a]
            return out[::-1]
        for b in sorted(edges.get(a, {})):
            if b not in prev:
                prev[b] = a
                queue.append(b)
    return None


def show(steps):
    for a, why, b in steps:
        print(f"  {a} {why}" + ("" if b == GOAL else f" {b}"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dc")
    p.add_argument("user")
    p.add_argument("--from", dest="start")
    a = p.parse_args()
    d = Domain(a.dc, a.user, os.environ["ADPASS"], dt.date.today())
    edges, enabled = build(d)
    if a.start:
        steps = chain(edges, a.start)
        print(f"{a.start}: " + (f"{len(steps)} steps to Tier 0"
                                if steps else "no chain to Tier 0"))
        show(steps or [])
        return
    chains = {u: chain(edges, u) for u in enabled}
    chains = {u: c for u, c in chains.items() if c}
    design = {u for u, c in chains.items()
              if len(c) == 2 and c[1][1].startswith("is Tier 0")}
    print(f"{len(design)} accounts are in a Tier 0 group")
    print(f"{len(chains) - len(design)} more have a chain to Tier 0")
    links = collections.Counter(
        s for u, c in chains.items() if u not in design for s in c[1:])
    for (x, why, y), n in sorted(
            links.items(), key=lambda t: (-t[1], t[0])):
        print(f"{n:4} {x} {why}" + ("" if y == GOAL else f" {y}"))


if __name__ == "__main__":
    main()
