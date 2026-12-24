"""Review an nftables rule set exported as JSON (nft -j list ruleset).

Usage: python3 fwreview.py ruleset.json [YEAR]

It reads the filter chains in order, as the firewall does, and
reports rules that accept too much, rules that are dated or marked
temporary, rules that an earlier rule shadows, cleartext protocols,
and chains that drop without logging. YEAR (default 2027) is "now",
for deciding which dates are in the past. It flags what to ask
about; it doesn't decide what's wrong. That needs the policy.
"""
import ipaddress
import json
import re
import sys

CLEAR = {("tcp", 21): "FTP", ("tcp", 23): "telnet",
         ("tcp", 80): "HTTP", ("udp", 69): "TFTP",
         ("udp", 161): "SNMP", ("udp", 514): "syslog"}


def net(right):
    if isinstance(right, dict) and "prefix" in right:
        p = right["prefix"]
        return ipaddress.ip_network(f"{p['addr']}/{p['len']}")
    return ipaddress.ip_network(right)


def ports(right):
    items = right["set"] if isinstance(right, dict) and "set" in right \
        else [right]
    out = set()
    for i in items:
        if isinstance(i, dict) and "range" in i:
            out.update(range(i["range"][0], i["range"][1] + 1))
        else:
            out.add(i)
    return out


def parse(rule):
    r = {"handle": rule["handle"], "chain": rule["chain"],
         "comment": rule.get("comment", ""), "src": None, "dst": None,
         "proto": None, "ports": None, "verdict": None, "plain": True}
    for e in rule["expr"]:
        if "match" in e:
            left, right = e["match"]["left"], e["match"]["right"]
            field = left.get("payload", {}).get("field")
            if field == "saddr":
                r["src"] = net(right)
            elif field == "daddr":
                r["dst"] = net(right)
            elif field == "dport":
                r["proto"] = left["payload"]["protocol"]
                r["ports"] = ports(right)
            else:
                r["plain"] = False      # ct state, iif, icmp type...
        elif "accept" in e or "drop" in e:
            r["verdict"] = "accept" if "accept" in e else "drop"
    return r


def within(inner, outer):
    if outer is None:
        return True
    return inner is not None and inner.subnet_of(outer)


def meets(a, b):
    return a is None or b is None or a.overlaps(b)


def covers(a, r):
    """Does rule a match every packet rule r matches?"""
    if not (within(r["src"], a["src"]) and within(r["dst"], a["dst"])):
        return False
    if a["proto"] is None:
        return True
    return a["proto"] == r["proto"] and r["ports"] <= a["ports"]


def overlaps(a, r):
    if not (meets(a["src"], r["src"]) and meets(a["dst"], r["dst"])):
        return False
    if a["proto"] is None or r["proto"] is None:
        return True
    return a["proto"] == r["proto"] and bool(a["ports"] & r["ports"])


def review(rules, year):
    found = []
    chains = {}
    for r in rules:
        chains.setdefault(r["chain"], []).append(r)
    for chain, rs in chains.items():
        plain = [r for r in rs if r["plain"] and r["verdict"]]
        for i, r in enumerate(plain):
            h, say = r["handle"], []
            if r["verdict"] == "accept" and r["proto"] is None:
                say.append("accepts every protocol and port")
            if r["src"] is not None and r["src"].prefixlen < 24:
                say.append(f"source is a /{r['src'].prefixlen}")
            dated = re.findall(r"\b(20\d\d)\b", r["comment"])
            temp = re.search(r"temp|remove|until", r["comment"], re.I)
            if temp or any(int(y) < year for y in dated):
                say.append(f"dated or temporary: \"{r['comment']}\"")
            for a in plain[:i]:
                if covers(a, r):
                    what = "redundant" if a["verdict"] == r["verdict"] \
                        else "never matches"
                    say.append(f"{what}: {a['handle']} covers it")
                    break
                if overlaps(a, r) and a["verdict"] != r["verdict"]:
                    say.append(f"partly shadowed by {a['handle']}")
            if r["verdict"] == "accept" and r["proto"]:
                clear = [name for (proto, port), name in CLEAR.items()
                         if proto == r["proto"] and port in r["ports"]]
                if clear:
                    say.append("allows cleartext " + ", ".join(clear))
            found += [(chain, h, s) for s in say]
        if not any("log" in e for r in rs for e in r["raw"]):
            found.append((chain, "-", "nothing in this chain logs"))
    return found


data = json.load(open(sys.argv[1]))["nftables"]
year = int(sys.argv[2]) if len(sys.argv) > 2 else 2027
rules = []
for item in data:
    if "rule" in item:
        r = parse(item["rule"])
        r["raw"] = item["rule"]["expr"]
        rules.append(r)
for chain, handle, issue in review(rules, year):
    print(f"{chain:<8} {str(handle):>6}  {issue}")
