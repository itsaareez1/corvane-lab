#!/usr/bin/env python3
"""Compare a cluster with Corvane's Container Standard, K01 to K14.

  python3 kubeaudit.py

Reads settings with kubectl and your own rights, and changes nothing.
The cluster's own parts (kube-system) and the auditors' are left out."""
import json
import re
import subprocess

OWN = {"kube-system", "kube-public", "kube-node-lease", "default", "audit"}
ACCEPTED = {"ops/log-agent /var/log"}         # K02, on the list since 2025
DOORS = {"partner/partner-api", "tracking/tracking"}           # K12
ADMINS = {"system:masters"}                                    # K07
REGISTRY = "registry.corvane.example/"
STRANGERS = {"system:anonymous", "system:unauthenticated"}


def get(kind):
    r = subprocess.run(["kubectl", "get", kind, "-A", "-o", "json"],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["items"]


def workloads():
    """(name, pod specification) of everything that starts pods."""
    for k in ("deployments", "daemonsets", "statefulsets", "cronjobs",
              "pods"):
        for x in get(k):
            m, s = x["metadata"], x["spec"]
            if m["namespace"] in OWN or m.get("ownerReferences"):
                continue
            if k == "cronjobs":
                s = s["jobTemplate"]["spec"]
            yield f"{m['namespace']}/{m['name']}", (
                s if k == "pods" else s["template"]["spec"])


bad = {f"K{n:02}": set() for n in range(1, 15)}
for name, pod in workloads():
    psc = pod.get("securityContext", {})
    for flag in ("hostPID", "hostNetwork", "hostIPC"):
        if pod.get(flag):
            bad["K02"].add(f"{name} {flag}")
    for v in pod.get("volumes", []):
        if "hostPath" in v and (
                w := f"{name} {v['hostPath']['path']}") not in ACCEPTED:
            bad["K02"].add(w)
    if pod.get("automountServiceAccountToken") is not False:
        bad["K06"].add(name)
    for c in pod["containers"] + pod.get("initContainers", []):
        sc = c.get("securityContext", {})
        if not sc.get("runAsNonRoot", psc.get("runAsNonRoot")):
            bad["K01"].add(name)
        if sc.get("privileged"):
            bad["K02"].add(f"{name} privileged")
        if sc.get("allowPrivilegeEscalation") is not False or \
                "ALL" not in sc.get("capabilities", {}).get("drop", []):
            bad["K03"].add(name)
        if not c["image"].startswith(REGISTRY) or not re.search(
                r":\d[^:]*$|@sha256:", c["image"]):
            bad["K04"].add(f"{name} {c['image']}")
        if "memory" not in c.get("resources", {}).get("limits", {}):
            bad["K05"].add(name)
        for e in c.get("env", []):
            if "value" in e and re.search("PASS|SECRET|TOKEN|KEY",
                                          e["name"]):
                bad["K11"].add(f"{name} {e['name']}")

rules = {("ClusterRole", "", r["metadata"]["name"]): r.get("rules") or []
         for r in get("clusterroles")}
rules.update({("Role", r["metadata"]["namespace"], r["metadata"]["name"]):
              r.get("rules") or [] for r in get("roles")})
for b in get("clusterrolebindings") + get("rolebindings"):
    ns, ref = b["metadata"].get("namespace", ""), b["roleRef"]
    rs = rules.get((ref["kind"], ns if ref["kind"] == "Role" else "",
                    ref["name"]), [])
    pods = any({"pods", "*"} & set(r.get("resources", [])) and
               {"create", "*"} & set(r["verbs"]) for r in rs)
    for s in b.get("subjects", []):
        who = f"{s.get('namespace', '')}/{s['name']}".lstrip("/")
        if s.get("namespace") in OWN or s["name"] in ADMINS:
            continue
        if ref["name"] == "cluster-admin":
            bad["K07"].add(who)
        if pods and s["kind"] == "ServiceAccount" and \
                who != "ci/deployer":
            bad["K08"].add(who)
        if s["name"] in STRANGERS and ref["name"] != \
                "system:public-info-viewer":
            bad["K13"].add(f"{s['name']} {ref['name']}")

closed = {p["metadata"]["namespace"] for p in get("networkpolicies")
          if not p["spec"].get("podSelector")
          and "Ingress" in p["spec"].get("policyTypes", [])}
for n in get("namespaces"):
    m = n["metadata"]
    if m["name"] in OWN:
        continue
    if m["name"] not in closed:
        bad["K09"].add(m["name"])
    if "pod-security.kubernetes.io/enforce" not in m.get("labels", {}):
        bad["K10"].add(m["name"])
for s in get("services"):
    n = f"{s['metadata']['namespace']}/{s['metadata']['name']}"
    if s["spec"]["type"] != "ClusterIP" and n not in DOORS:
        bad["K12"].add(n)
bound = {b["spec"]["policyName"] for b in
         get("validatingadmissionpolicybindings")
         if "Deny" in b["spec"]["validationActions"]}
if not bound:
    bad["K14"].add("no policy")

TEXT = """Programs don't run as root
No privileged containers or host folders
Containers give up extra rights
Images: own registry, fixed version
Every container has a memory limit
Account tokens only where they're needed
Only named groups are cluster-admin
No program but the pipeline may start pods
Every namespace starts with "deny"
Every namespace has a security level
No passwords in plain settings
Only known services are open to outside
Strangers may do nothing
A policy checks images at the door""".split("\n")
for (k, found), text in zip(bad.items(), TEXT):
    print(f"{k}  {'FAIL' if found else 'ok  '}  {text}")
    for x in sorted(found):
        print("            -", x)
print(f"\n{sum(map(bool, bad.values()))} of {len(bad)} fail")
