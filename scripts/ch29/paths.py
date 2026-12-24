#!/usr/bin/env python3
"""Which program could become more than it is? python3 paths.py

Adds up the rights of every service account and names the dangerous
ones. Reads only. Needs the right to read roles and bindings."""
import collections
import json
import subprocess

OWN = {"kube-system", "kube-public", "kube-node-lease", "audit"}
CLOSED = {"baseline", "restricted"}


def get(kind):
    r = subprocess.run(["kubectl", "get", kind, "-A", "-o", "json"],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["items"]


level = {n["metadata"]["name"]: n["metadata"].get("labels", {}).get(
    "pod-security.kubernetes.io/enforce", "none")
    for n in get("namespaces")}
rules = {(r["kind"], r["metadata"].get("namespace"),
          r["metadata"]["name"]): r.get("rules") or []
         for k in ("clusterroles", "roles") for r in get(k)}
rights = collections.defaultdict(list)        # account: (place, rule)
for b in get("clusterrolebindings") + get("rolebindings"):
    ns, ref = b["metadata"].get("namespace"), b["roleRef"]
    at = ns if ref["kind"] == "Role" else None
    for s in b.get("subjects", []):
        if s["kind"] == "ServiceAccount" and s["namespace"] not in OWN:
            for r in rules.get((ref["kind"], at, ref["name"]), []):
                rights[f"{s['namespace']}/{s['name']}"].append(
                    (ns or "*", r))


def places(who, resource, *verbs):
    """Namespaces in which this account may do this to that."""
    return sorted({ns for ns, r in rights[who]
                   if {resource, "*"} & set(r.get("resources", []))
                   and {*verbs, "*"} & set(r["verbs"])})


def show(ns):
    return "every namespace" if "*" in ns else ", ".join(ns)


for who in sorted(rights):
    print(who)
    if pods := places(who, "pods", "create"):
        print("   starts pods in", show(pods))
        reach = level if "*" in pods else pods
        if [n for n in reach if level[n] not in CLOSED]:
            print("   -> and nothing stops a pod with the node's disk")
    if sec := places(who, "secrets", "get", "list"):
        print("   reads secrets in", show(sec))
    if places(who, "clusterrolebindings", "create"):
        print("   -> gives itself any right")
    if places(who, "users", "impersonate"):
        print("   acts as somebody else")
if not rights:
    print("no program has rights of its own")
