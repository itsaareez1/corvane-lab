#!/usr/bin/env python3
"""Who can become an administrator, in one step or in several?

  python3 whocan.py PROFILE

Reads one export, "aws iam get-account-authorization-details", and looks
for three things: administrators, identities that may change rights, and
identities that may start a function under somebody else's role. Real
tools know many more ways; see 28.5."""
import json
import re
import subprocess
import sys


def listed(x):
    return x if isinstance(x, list) else [x]


def match(pattern, word):
    p = re.escape(pattern).replace(r"\*", ".*")
    return re.fullmatch(p, word, re.I) is not None


class Identity:
    def __init__(self, d, managed):
        self.name = d.get("UserName") or d["RoleName"]
        self.kind = "user" if "UserName" in d else "role"
        self.arn = d["Arn"]
        docs = [p["PolicyDocument"] for p in
                d.get("UserPolicyList", []) + d.get("RolePolicyList", [])]
        docs += [managed[p["PolicyArn"]]
                 for p in d["AttachedManagedPolicies"]]
        self.rules = [s for x in docs for s in listed(x["Statement"])]
        self.trust = d.get("AssumeRolePolicyDocument", {}).get(
            "Statement", [])

    def may(self, action, on="*"):
        yes = False
        for s in self.rules:
            if "NotAction" in s:
                hit = not any(match(a, action)
                              for a in listed(s["NotAction"]))
            else:
                hit = any(match(a, action) for a in listed(s["Action"]))
            if hit and any(match(r, on) for r in listed(s["Resource"])):
                if s["Effect"] == "Deny":
                    return False
                yes = True
        return yes

    def admin(self):
        return self.may("iam:AttachUserPolicy") and self.may("s3:GetObject")


def main():
    r = subprocess.run(["aws", "iam", "get-account-authorization-details",
                        "--profile", sys.argv[1], "--output", "json"],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    managed = {p["Arn"]: next(v["Document"] for v in p["PolicyVersionList"]
                              if v["IsDefaultVersion"])
               for p in d["Policies"]}
    all_ = [Identity(x, managed)
            for x in d["UserDetailList"] + d["RoleDetailList"]]
    for i in all_:
        if i.admin():
            print(f"{i.kind} {i.name}\n    is an administrator")
            continue
        if i.may("iam:PutUserPolicy", i.arn) or i.may(
                "iam:AttachUserPolicy", i.arn):
            print(f"{i.kind} {i.name}\n    may give itself any right")
        if not i.may("lambda:CreateFunction"):
            continue
        for t in all_:
            if t.kind == "role" and t.admin() and "lambda.amazonaws" in \
                    json.dumps(t.trust) and i.may("iam:PassRole", t.arn):
                print(f"{i.kind} {i.name}\n    can start a function as "
                      f"{t.name},\n    which is an administrator")


main()
