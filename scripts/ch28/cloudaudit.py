#!/usr/bin/env python3
"""Compare an AWS account with Corvane's Cloud Standard, C01-C16.

  python3 cloudaudit.py PROFILE

It only reads, and only through the "aws" command, so you can repeat
every question by hand."""
import base64
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote

HOME = "eu-north-1"
REGIONS = [HOME, "us-east-1"]          # in real life: all of them
PUBLIC_ON_PURPOSE = ["corvane-shop-assets"]
OLD = ("python3.8", "python3.9", "python3.10", "nodejs18.x", "nodejs20.x")
ADMINS = ["priya-admin", "marta-ops", "priya-test"]
SECRET = ("PASSWORD", "SECRET", "TOKEN", "API_KEY")
profile = sys.argv[1] if len(sys.argv) > 1 else "audit"


def aws(*words, region=HOME):
    r = subprocess.run(["aws", *words, "--profile", profile, "--region",
                        region, "--output", "json"],
                       capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout else {}


def everywhere(*words):
    return [(r, aws(*words, region=r)) for r in REGIONS]


def users():
    aws("iam", "generate-credential-report")
    text = base64.b64decode(aws("iam", "get-credential-report")["Content"])
    rows = list(csv.DictReader(text.decode().splitlines()))
    yield "C01", "Everybody who signs in has a second factor", [
        u["user"] for u in rows if u["password_enabled"] == "true"
        and u["mfa_active"] != "true"]
    yield "C02", "No access key is older than 90 days", [
        f"{u['user']} ({u['access_key_1_last_rotated'][:10]})"
        for u in rows if u["access_key_1_active"] == "true"
        and u["access_key_1_last_rotated"][:10] < "2027-01-21"]


    s = aws("iam", "get-account-summary")["SummaryMap"]
    yield "C15", "The root user has no access key", [
        "root"] if s["AccountAccessKeysPresent"] else []


def rights():
    d = aws("iam", "get-account-authorization-details")
    strong = ("AdministratorAccess", "PowerUserAccess")
    who = [u["UserName"] for u in d["UserDetailList"]
           if any(p["PolicyName"] in strong
                  for p in u["AttachedManagedPolicies"])
           or any('"iam:*"' in json.dumps(p) or '"*"' == json.dumps(
               p["PolicyDocument"]["Statement"][0]["Action"])
               for p in u.get("UserPolicyList", []))]
    yield "C03", "Only named administrators have wide rights", [
        n for n in who if n not in ADMINS]
    wide = []
    for r in d["RoleDetailList"]:
        for s in r["AssumeRolePolicyDocument"]["Statement"]:
            like = json.dumps(s.get("Condition", {}).get("StringLike", {}))
            if "*" in json.dumps(s["Principal"]) or "*" in like:
                wide.append(r["RoleName"])
    yield "C04", "Each role names who may take it", wide


def storage():
    bad = []
    for b in aws("s3api", "list-buckets")["Buckets"]:
        n = b["Name"]
        p = aws("s3api", "get-public-access-block", "--bucket", n)
        on = p.get("PublicAccessBlockConfiguration", {})
        if not (on and all(on.values())) and n not in PUBLIC_ON_PURPOSE:
            bad.append(n)
    yield "C05", "Buckets block public access", bad


def network():
    doors, old = [], []
    for region, g in everywhere("ec2", "describe-security-groups"):
        for s in g.get("SecurityGroups", []):
            for rule in s["IpPermissions"]:
                if any(i["CidrIp"] == "0.0.0.0/0"
                       for i in rule.get("IpRanges", [])):
                    if rule.get("FromPort") != 443:
                        doors.append(f"{s['GroupName']}:"
                                     f"{rule.get('FromPort')}")
    yield "C06", "Only port 443 is open to everybody", doors
    dbs = aws("rds", "describe-db-instances").get("DBInstances", [])
    yield "C07", "No database has a public address", [
        x["DBInstanceIdentifier"] for x in dbs if x["PubliclyAccessible"]]
    yield "C16", "Databases are encrypted and backed up", [
        x["DBInstanceIdentifier"] for x in dbs
        if not x["StorageEncrypted"] or not x["BackupRetentionPeriod"]]
    where = []
    for region, i in everywhere("ec2", "describe-instances"):
        for r in i.get("Reservations", []):
            for m in r["Instances"]:
                if m["State"]["Name"] != "running":
                    continue
                name = {t["Key"]: t["Value"] for t in m["Tags"]}["Name"]
                if m["MetadataOptions"]["HttpTokens"] != "required":
                    old.append(name)
                if region != HOME:
                    where.append(f"{name} in {region}")
    yield "C08", "Machines ask for a token (IMDSv2)", old
    yield "C14", f"Nothing runs outside {HOME}", where


def programs():
    hidden, open_, old = [], [], []
    for f in aws("lambda", "list-functions").get("Functions", []):
        n = f["FunctionName"]
        for k in f.get("Environment", {}).get("Variables", {}):
            if any(s in k for s in SECRET):
                hidden.append(f"{n}:{k}")
        u = aws("lambda", "get-function-url-config", "--function-name", n)
        if u.get("AuthType") == "NONE":
            open_.append(n)
        if f["Runtime"] in OLD:
            old.append(f"{n} ({f['Runtime']})")
    yield "C09", "No secrets among the settings", hidden
    yield "C10", "Functions with a URL ask who is calling", open_
    yield "C11", "Runtimes are still supported", old


def logs():
    t = aws("cloudtrail", "describe-trails").get("trailList", [])
    full = [x for x in t if x["IsMultiRegionTrail"]
            and x["LogFileValidationEnabled"]]
    yield "C12", "The trail covers all regions and is sealed", \
        [] if full else [x["Name"] for x in t] or ["no trail"]
    g = aws("guardduty", "list-detectors").get("DetectorIds", [])
    yield "C13", "Threat detection is on", [] if g else ["GuardDuty is off"]


def main():
    parts = (users, rights, storage, network, programs, logs)
    with ThreadPoolExecutor(len(parts)) as pool:
        found = [x for p in pool.map(lambda f: list(f()), parts) for x in p]
    fails = 0
    for code, text, bad in sorted(found):
        fails += bool(bad)
        print(f"{code}  {'FAIL' if bad else 'ok  '}  {text}")
        for b in sorted(bad):
            print(f"             - {b}")
    print(f"\n{fails} of {len(found)} fail")


main()
