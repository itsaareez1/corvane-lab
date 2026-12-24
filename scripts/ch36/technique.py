#!/usr/bin/env python3
"""technique.py T1486: what ATT&CK says about one technique.
Who uses it, what prevents it, and which logs show it on Linux."""
import sys

from attack import Attack, number

a = Attack()
t = a.technique(sys.argv[1])
if not t:
    sys.exit("no technique with that number")
into = [x for x in a.every if x.get("target_ref") == t["id"]]
src = lambda kind, rel: sorted(
    (a.by[x["source_ref"]] for x in into
     if x["relationship_type"] == rel and x["source_ref"] in a.by
     and a.by[x["source_ref"]]["type"] == kind), key=number)
tactics = ", ".join(p["phase_name"] for p in t["kill_chain_phases"])
print(f"{number(t)} {t['name']} ({tactics})")
print(f"used by {len(src('intrusion-set', 'uses'))} groups and "
      f"{len(src('malware', 'uses')) + len(src('tool', 'uses'))} programs")
for m in src("course-of-action", "mitigates"):
    print(f"prevent  {number(m)} {m['name']}")
for d in src("x-mitre-detection-strategy", "detects"):
    print(f"detect   {number(d)} {d['name']}")
    seen = []
    for ref in d["x_mitre_analytic_refs"]:
        an = a.by[ref]
        if "Linux" not in an["x_mitre_platforms"]:
            continue
        for s in an["x_mitre_log_source_references"]:
            comp = a.by[s["x_mitre_data_component_ref"]]["name"]
            if (comp, s["name"]) not in seen:
                seen.append((comp, s["name"]))
                print(f"  Linux log  {comp:<28}{s['name']}")
