"""seed.py: sets up git.lab.test the way Corvane's GitHub organization
looks on Thursday 25 March 2027 (Chapter 22). Runs once, as the
ci-seed job, and does nothing if the organization is already there.

- People: Priya (owner), Jonas at Harbourlight Digital (the agency
  that built the shop), release-bot (publishes releases) and pentest
  (your firm's account, as Amendment 8 allows).
- Repositories, with their history rebuilt from the lab's own source:
  corvane/portal, corvane/shop and corvane/label-service.
- Organization secrets every workflow can read: RELEASE_TOKEN
  (release-bot's token) and AWS_SECRET_ACCESS_KEY (a stand-in: the
  lab has no AWS).
Everything is made up. LAB ONLY.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

API = "https://git.lab.test/api/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, "files")
WORK = "/tmp/seed"
ACCOUNTS = json.load(open(os.path.join(HERE, "accounts.json")))
ADMIN = ("site-admin", os.environ["SITE_ADMIN_PASSWORD"])


def call(method, path, body=None, auth=ADMIN, ok=(200, 201, 204)):
    req = urllib.request.Request(API + path, method=method)
    user, pw = auth
    req.add_header("Authorization", "Basic " + base64.b64encode(
        f"{user}:{pw}".encode()).decode())
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, data) as r:
            text = r.read().decode()
            return json.loads(text) if text else None
    except urllib.error.HTTPError as e:
        if e.code in ok:
            return None
        sys.exit(f"seed: {method} {path}: {e.code} {e.read().decode()}")


def wait():
    for _ in range(90):
        try:
            urllib.request.urlopen(API.replace("/api/v1", "/api/healthz"))
            return
        except OSError:
            time.sleep(2)
    sys.exit("seed: git.lab.test did not start")


def git(*args, cwd, env=None):
    subprocess.run(["git", *args], cwd=cwd, check=True, env=env,
                   stdout=subprocess.DEVNULL)


def build_repo(name, history):
    """history: list of (date, author, message, {path: source or None})
    where source is a path under /src or files/, or None to delete."""
    d = os.path.join(WORK, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    git("init", "-q", "-b", "main", cwd=d)
    for date, author, message, changes in history:
        for path, src in changes.items():
            dst = os.path.join(d, path)
            if src is None:
                git("rm", "-q", "-r", path, cwd=d)
                continue
            os.makedirs(os.path.dirname(dst) or d, exist_ok=True)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy(src, dst)
            git("add", path, cwd=d)
        who, email = ACCOUNTS["authors"][author]
        env = dict(os.environ, GIT_AUTHOR_NAME=who, GIT_AUTHOR_EMAIL=email,
                   GIT_COMMITTER_NAME=who, GIT_COMMITTER_EMAIL=email,
                   GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        git("commit", "-q", "-m", message, cwd=d, env=env)
    return d


def push(name, d, user):
    pw = [u for u in ACCOUNTS["users"] if u["username"] == user][0]["password"]
    url = f"https://{user}:{pw}@git.lab.test/corvane/{name}.git"
    git("push", "-q", url, "main", cwd=d)


F = lambda *p: os.path.join(FILES, *p)          # noqa: E731
RC5 = "/src/rc5"

PORTAL = [
    ("2021-03-08T10:12:00+01:00", "arvid", "Customer portal: first version",
     {"README.md": F("portal", "README.md"),
      "app/portal.py": "/src/portal/portal.py",
      "app/s3sig.py": "/src/portal/s3sig.py",
      "app/templates": "/src/p215/templates"}),
    ("2021-06-02T14:40:00+02:00", "arvid", "Partner API v1 (API keys)",
     {"app/partnerapi.py": f"{RC5}/partnerapi.py"}),
    ("2024-02-12T09:05:00+01:00", "priya",
     "Partner API v2: OAuth 2.0 client credentials and JWTs",
     {"app/openapi-v2.json": f"{RC5}/openapi-v2.json",
      "app/partner_migrate.py": f"{RC5}/partner_migrate.py"}),
    ("2024-04-15T16:21:00+02:00", "priya", "Deploy script for ECS",
     {"deploy/deploy.sh": F("portal", "deploy.sh"),
      "deploy/prod.env": F("portal", "prod.env")}),
    ("2024-04-15T17:02:00+02:00", "priya",
     "Remove prod.env: secrets come from Secrets Manager",
     {"deploy/prod.env": None, ".gitignore": F("portal", "gitignore")}),
    ("2026-01-19T11:30:00+01:00", "priya", "GraphQL for dashboards",
     {"requirements.txt": F("portal", "requirements.txt")}),
    ("2026-11-04T13:15:00+01:00", "priya",
     "CI: tests and releases on the shared runner",
     {".github/workflows/ci.yml": F("portal", "ci.yml"),
      "tests/test_openapi.py": F("portal", "test_openapi.py")}),
    ("2026-12-14T22:40:00+01:00", "priya", "Release 2.15.0-rc5",
     {"app/portal.py": f"{RC5}/portal.py"}),
]

SHOP = [
    ("2026-09-21T10:00:00+02:00", "jonas", "Shop: catalogue and cart",
     {"README.md": F("shop", "README.md"),
      "shop/shop.py": f"{RC5}/shop.py",
      "requirements.txt": F("shop", "requirements.txt")}),
    ("2026-10-05T15:20:00+02:00", "jonas", "Database setup",
     {"shop/shop_migrate.py": f"{RC5}/shop_migrate.py"}),
    ("2026-10-19T11:45:00+02:00", "jonas",
     "Payments through the provider (test keys for now)",
     {"shop/settings.py": F("shop", "settings-2026-10-19.py")}),
    ("2026-10-20T09:10:00+02:00", "jonas", "Read the payment keys from env",
     {"shop/settings.py": None}),
    ("2026-11-06T14:00:00+01:00", "jonas", "CI on Corvane's runner",
     {".github/workflows/shop.yml": F("shop", "shop.yml"),
      "ci/test.sh": F("shop", "test.sh")}),
    ("2026-11-24T16:30:00+01:00", "jonas", "Live order updates (WebSocket)",
     {"shop/shop_ws.py": f"{RC5}/shop_ws.py"}),
]

LABELS = [
    ("2019-05-14T13:00:00+02:00", "tomas", "Label Service 1.0",
     {"README.md": F("label-service", "README.md"),
      "Build.java": "/src/labels/Build.java",
      "src": "/src/labels/src"}),
    ("2019-11-02T10:30:00+01:00", "tomas",
     "Label Service 1.4.0: barcodes from the barcode tool",
     {"bin/barcode": "/src/labels/bin/barcode"}),
]


def main():
    wait()
    if call("GET", "/orgs/corvane", ok=(404,)) is not None:
        print("seed: already done")
        return
    for u in ACCOUNTS["users"]:
        call("POST", "/admin/users", {
            "username": u["username"], "full_name": u["full_name"],
            "email": u["email"], "password": u["password"],
            "must_change_password": False, "visibility": "private"})
    call("POST", "/orgs", {"username": "corvane",
                           "full_name": "Corvane Logistics",
                           "visibility": "private"})
    owners = [t for t in call("GET", "/orgs/corvane/teams")
              if t["name"] == "Owners"][0]
    call("PUT", f"/teams/{owners['id']}/members/priya")
    repos = {"portal": PORTAL, "shop": SHOP, "label-service": LABELS}
    for name in repos:
        call("POST", "/orgs/corvane/repos", {
            "name": name, "private": True, "default_branch": "main"})
    code = {"repo.code": "write", "repo.actions": "read",
            "repo.pulls": "write", "repo.issues": "write"}
    for team in ACCOUNTS["teams"]:
        units = {k: team["permission"] for k in code}
        units["repo.actions"] = "read"
        units["repo.packages"] = team.get("packages", "read")
        t = call("POST", "/orgs/corvane/teams", {
            "name": team["name"], "description": team["description"],
            "permission": team["permission"], "units_map": units,
            "includes_all_repositories": False})
        for r in team["repos"]:
            call("PUT", f"/teams/{t['id']}/repos/corvane/{r}")
        for m in team["members"]:
            call("PUT", f"/teams/{t['id']}/members/{m}")
    bot = [u for u in ACCOUNTS["users"] if u["username"] == "release-bot"][0]
    tok = call("POST", "/users/release-bot/tokens",
               {"name": "releases", "scopes": ["write:package",
                                               "read:repository",
                                               "read:user"]},
               auth=("release-bot", bot["password"]))
    secrets = {"RELEASE_TOKEN": tok["sha1"],
               "AWS_SECRET_ACCESS_KEY": ACCOUNTS["aws_stand_in"]}
    for k, v in secrets.items():
        call("PUT", f"/orgs/corvane/actions/secrets/{k}", {"data": v})
    # Last, the code: each push runs that repository's workflow.
    pusher = {"portal": "priya", "shop": "jonas.hl",
              "label-service": "priya"}
    for name, history in repos.items():
        push(name, build_repo(name, history), pusher[name])
    print("seed: done")


if __name__ == "__main__":
    main()
