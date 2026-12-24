"""Reads MITRE ATT&CK's data file. Used by group.py and plan.py."""
import json

FILE = "/opt/intel/enterprise-attack-20.1.json"


def number(o):
    """T1486, G1024, TA0040: the number that people use."""
    for r in o.get("external_references", []):
        if r.get("source_name") == "mitre-attack":
            return r["external_id"]
    return ""


class Attack:
    def __init__(self):
        rows = [o for o in json.load(open(FILE))["objects"]
                if not o.get("revoked")
                and not o.get("x_mitre_deprecated")]
        self.by = {o["id"]: o for o in rows}
        kind = lambda k: [o for o in rows if o["type"] == k]
        self.version = kind("x-mitre-collection")[0]["x_mitre_version"]
        self.groups = kind("intrusion-set")
        self.techniques = kind("attack-pattern")
        self.every = kind("relationship")
        self.links = [o for o in self.every
                      if o["relationship_type"] == "uses"]
        names = {o["x_mitre_shortname"]: o["name"]
                 for o in kind("x-mitre-tactic")}
        order = kind("x-mitre-matrix")[0]["tactic_refs"]
        self.tactics = [self.by[t]["x_mitre_shortname"] for t in order]
        self.tactic_name = names

    def group(self, name):
        for g in self.groups:
            if name.lower() in [number(g).lower()] + [
                    a.lower() for a in g.get("aliases", [g["name"]])]:
                return g

    def used_by(self, g, kind="attack-pattern"):
        got = [self.by[x["target_ref"]] for x in self.links
               if x["source_ref"] == g["id"]
               and x["target_ref"] in self.by]
        return [o for o in got if o["type"] == kind]

    def first_tactic(self, t):
        mine = [p["phase_name"] for p in t.get("kill_chain_phases", [])]
        return min(mine, key=self.tactics.index) if mine else ""

    def technique(self, num):
        for t in self.techniques:
            if number(t) == num:
                return t
