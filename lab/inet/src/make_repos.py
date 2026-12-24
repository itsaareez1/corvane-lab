#!/usr/bin/env python3
"""Build the Git repositories on code.osint.test.

Commit dates and authors are fixed, so commit hashes are the same on
every build. Run in the lab's Kali container:  python3 make_repos.py

The credentials below are fakes made for the book. They have the
shape of real ones, so secret scanners find them, but they were
never issued by anyone and can't be used anywhere.
"""
import json
import os
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "data", "sites", "code.osint.test")
DATA = os.path.join(HERE, "..", "data", "code")

# Decodes to 123456789012, the example account in AWS documentation.
FAKE_AWS_ID = "AKIABZPUZDIKGWQ4OTS3"
FAKE_AWS_SECRET = "kR9vT2mQx7LpW4nZ8sYb3HcF6jDg1Ue5Ao0iNqVe"
FAKE_PARTNER_KEY = "cvk_live_7d41e9a0b35c4f2a9e18c6d2f04b7a93"

PRIYA = ("Priya Nandakumar", "priya.nandakumar@corvane.example")
LARS = ("Lars Eide", "lars.eide@corvane.example")
TOM = ("Tom Verhoeven", "tom@verhoeven-dev.example")

REPOS = {
    ("corvane", "carrier-api-examples"): {
        "description": "Sample code for carriers using the Corvane "
                       "Partner API",
        "language": "Python", "created": "2024-10-21T08:04:11Z",
        "commits": [
            (PRIYA, "2024-10-21T10:04:11+02:00", "Initial examples", {
                "README.md": """# Corvane Partner API examples

Sample code for carriers and customers using the Corvane Partner
API. Ask your Corvane contact for an API key, then:

    export PARTNER_API_KEY=cvk_test_<your sandbox key>
    python3 python/track_shipment.py CV-1042-7781

Keys starting cvk_test_ work against the sandbox only.
""",
                "python/track_shipment.py": """import os
import sys

import requests

BASE_URL = "https://api.corvane.example/v1"
KEY = os.environ["PARTNER_API_KEY"]

r = requests.get(f"{BASE_URL}/shipments/{sys.argv[1]}",
                 headers={"X-API-Key": KEY}, timeout=10)
print(r.json())
""",
                "curl/track.sh": """#!/bin/sh
curl -s -H "X-API-Key: $PARTNER_API_KEY" \\
    "https://api.corvane.example/v1/shipments/$1"
"""}),
            (LARS, "2024-11-06T16:22:40+01:00",
             "Add UAT quickstart for carrier onboarding", {
                "quickstart/README.md": """# Quickstart (UAT)

Run quickstart.py to check your carrier account works before go-live.
Settings are in config.ini.
""",
                "quickstart/config.ini": f"""[partner]
base_url = https://partner-uat.corvane.example/v1
carrier_id = NORDFRAKT
api_key = {FAKE_PARTNER_KEY}
""",
                "quickstart/quickstart.py": """import configparser

import requests

cfg = configparser.ConfigParser()
cfg.read("config.ini")
p = cfg["partner"]
r = requests.get(p["base_url"] + "/carriers/" + p["carrier_id"],
                 headers={"X-API-Key": p["api_key"]}, timeout=10)
print(r.status_code, r.json())
"""}),
            (LARS, "2024-11-07T09:15:02+01:00",
             "Read API key from environment, not config.ini", {
                "quickstart/config.ini": None,
                "quickstart/quickstart.py": """import os

import requests

BASE_URL = os.environ.get("PARTNER_BASE_URL",
                          "https://api.corvane.example/v1")
CARRIER = os.environ["CARRIER_ID"]
r = requests.get(f"{BASE_URL}/carriers/{CARRIER}",
                 headers={"X-API-Key": os.environ["PARTNER_API_KEY"]},
                 timeout=10)
print(r.status_code, r.json())
""",
                "quickstart/README.md": """# Quickstart

    export PARTNER_API_KEY=cvk_test_<your sandbox key>
    export CARRIER_ID=<your carrier id>
    python3 quickstart.py
"""}),
            (PRIYA, "2025-03-18T11:40:27+01:00", "Document rate limits", {
                "README.md": """# Corvane Partner API examples

Sample code for carriers and customers using the Corvane Partner
API. Ask your Corvane contact for an API key, then:

    export PARTNER_API_KEY=cvk_test_<your sandbox key>
    python3 python/track_shipment.py CV-1042-7781

Keys starting cvk_test_ work against the sandbox only.

Rate limits: 600 requests a minute per key. Over the limit you get
HTTP 429 with a Retry-After header.
"""}),
        ]},
    ("corvane", "tracking-widget"): {
        "description": "Embeddable shipment tracking widget",
        "language": "JavaScript", "created": "2023-05-09T12:00:41Z",
        "commits": [
            (PRIYA, "2023-05-09T14:00:41+02:00", "Tracking widget v1", {
                "README.md": "# Tracking widget\n\nAdd "
                             "`<script src=\"widget.js\"></script>` "
                             "and a `<div id=\"corvane-track\">`.\n",
                "widget.js": "(function () {\n  var el = document."
                             "getElementById('corvane-track');\n  "
                             "el.innerHTML = '<a href=\"https://portal."
                             "corvane.example/track\">Track your "
                             "shipment</a>';\n})();\n"}),
        ]},
    ("corvane", "status-page"): {
        "description": "Static status page for portal and API",
        "language": "HTML", "created": "2024-02-12T09:30:00Z",
        "commits": [
            (PRIYA, "2024-02-12T10:30:00+01:00", "Status page", {
                "index.html": "<h1>Corvane service status</h1>\n"
                              "<p>Portal: operational</p>\n"
                              "<p>Partner API: operational</p>\n"}),
        ]},
    ("tverhoeven-dev", "invoice-worker"): {
        "description": "Invoice PDF worker (contract work)",
        "language": "Python", "created": "2026-07-02T16:40:12Z",
        "commits": [
            (TOM, "2026-07-02T18:40:12+02:00", "Invoice worker, first version",
             {
                "README.md": """# invoice-worker

Nightly job that renders invoice PDFs and uploads them to S3.
Written for Corvane Logistics' customer portal, contract work 2026.
""",
                "requirements.txt": "boto3==1.39.4\nPyMySQL==1.1.1\n"
                                    "weasyprint==65.1\n",
                "settings.py": f"""AWS_REGION = "eu-north-1"
AWS_ACCESS_KEY_ID = "{FAKE_AWS_ID}"
AWS_SECRET_ACCESS_KEY = "{FAKE_AWS_SECRET}"
S3_BUCKET = "corvane-portal-invoices"

DB_HOST = "portal-db.cq8xk2v7.eu-north-1.rds.amazonaws.com"
DB_USER = "invoiceworker"
DB_NAME = "portal"
""",
                "worker.py": """import boto3

import settings

s3 = boto3.client(
    "s3", region_name=settings.AWS_REGION,
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY)


def upload(invoice_id, pdf_bytes):
    s3.put_object(Bucket=settings.S3_BUCKET,
                  Key=f"invoices/{invoice_id}.pdf", Body=pdf_bytes)
"""}),
            (TOM, "2026-07-03T08:05:51+02:00",
             "Move secrets to environment variables", {
                "settings.py": """import os

AWS_REGION = "eu-north-1"
AWS_ACCESS_KEY_ID = os.environ["AWS_ACCESS_KEY_ID"]
AWS_SECRET_ACCESS_KEY = os.environ["AWS_SECRET_ACCESS_KEY"]
S3_BUCKET = "corvane-portal-invoices"

DB_HOST = "portal-db.cq8xk2v7.eu-north-1.rds.amazonaws.com"
DB_USER = "invoiceworker"
DB_NAME = "portal"
"""}),
        ]},
}


def git(cwd, *args, env=None):
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True,
                          capture_output=True, text=True).stdout.strip()


def build(owner, name, spec):
    work = tempfile.mkdtemp()
    git(work, "init", "-q", "-b", "main")
    for (author, email), date, msg, files in spec["commits"]:
        for path, content in files.items():
            full = os.path.join(work, path)
            if content is None:
                git(work, "rm", "-q", path)
                continue
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as f:
                f.write(content)
            git(work, "add", path)
        env = dict(os.environ, GIT_AUTHOR_NAME=author,
                   GIT_AUTHOR_EMAIL=email, GIT_COMMITTER_NAME=author,
                   GIT_COMMITTER_EMAIL=email, GIT_AUTHOR_DATE=date,
                   GIT_COMMITTER_DATE=date)
        git(work, "-c", "commit.gpgsign=false", "commit", "-q", "-m", msg,
            env=env)
    bare = os.path.join(SITE, owner, name + ".git")
    git(work, "clone", "-q", "--bare", work, bare)
    git(bare, "remote", "remove", "origin")
    git(bare, "update-server-info")
    head_files = {}
    for path in git(work, "ls-files").splitlines():
        with open(os.path.join(work, path)) as f:
            head_files[path] = f.read()
    pushed = spec["commits"][-1][1]
    shutil.rmtree(work)
    return head_files, pushed


def main():
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.rmtree(DATA, ignore_errors=True)
    os.makedirs(DATA)
    owners, search = {}, []
    for (owner, name), spec in REPOS.items():
        files, pushed = build(owner, name, spec)
        base = f"http://code.osint.test/{owner}/{name}"
        meta = {"name": name, "full_name": f"{owner}/{name}",
                "owner": {"login": owner}, "private": False,
                "fork": False, "description": spec["description"],
                "language": spec["language"], "html_url": base,
                "clone_url": base + ".git",
                "created_at": spec["created"], "pushed_at": pushed}
        owners.setdefault(owner, []).append(meta)
        for path, text in files.items():
            search.append({"name": os.path.basename(path), "path": path,
                           "repository": {"full_name": f"{owner}/{name}"},
                           "html_url": f"{base}/blob/main/{path}",
                           "text": text})
        rows = "".join(f'<li><a href="blob/main/{p}">{p}</a></li>'
                       for p in sorted(files))
        readme = files.get("README.md", "")
        page = os.path.join(SITE, owner, name, "index.html")
        os.makedirs(os.path.dirname(page), exist_ok=True)
        with open(page, "w") as f:
            f.write(f"<!DOCTYPE html><html><head><title>{owner}/{name}"
                    f"</title></head><body><h1>{owner}/{name}</h1>"
                    f"<p>{spec['description']}</p><p>Clone: "
                    f"<code>git clone {base}.git</code></p><ul>{rows}"
                    f"</ul><pre>{readme}</pre></body></html>\n")
        for p, text in files.items():
            blob = os.path.join(SITE, owner, name, "blob", "main", p)
            os.makedirs(os.path.dirname(blob), exist_ok=True)
            with open(blob, "w") as f:
                f.write(text)
    for owner, repos in owners.items():
        kind = "orgs" if owner == "corvane" else "users"
        api = os.path.join(SITE, "api", kind, owner, "repos")
        os.makedirs(os.path.dirname(api), exist_ok=True)
        with open(api, "w") as f:
            json.dump(repos, f, indent=2)
        links = "".join(f'<li><a href="/{owner}/{r["name"]}">{r["name"]}'
                        f'</a>: {r["description"]}</li>' for r in repos)
        with open(os.path.join(SITE, owner, "index.html"), "w") as f:
            f.write(f"<!DOCTYPE html><html><head><title>{owner}</title>"
                    f"</head><body><h1>{owner}</h1><ul>{links}</ul>"
                    f"</body></html>\n")
    with open(os.path.join(DATA, "search.json"), "w") as f:
        json.dump(search, f, indent=1)
    print("repositories written to", os.path.abspath(SITE))


if __name__ == "__main__":
    main()
