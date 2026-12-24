#!/bin/bash
# Builds the Git repository for Range Challenge 6 and publishes it
# on web01 as a "dumb HTTP" repository (plain static files).
# The repository is already in site/dev/; run this only to rebuild it.
# Dates are fixed so the commit IDs come out the same every time.
set -euo pipefail
cd "$(dirname "$0")"
OUT=site/dev/ops-tools.git
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

# The flag, encoded so a quick grep of the lab files doesn't show it.
KEY=$(echo Q09SVkFORXtkZWxldGVkX2lzX25vdF9nb25lfQo= | base64 -d)

export GIT_AUTHOR_NAME="Priya Nandakumar" GIT_AUTHOR_EMAIL=priya@corvane.example
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME"
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
commit() {   # commit "date" "message"
  export GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1"
  git -C "$WORK" add -A
  git -C "$WORK" commit -q -m "$2"
}

git -C "$WORK" init -q -b main
git -C "$WORK" config commit.gpgsign false

cat > "$WORK/README.md" <<'EOF'
# ops-tools

Small scripts the Corvane operations team runs by hand.
EOF
cat > "$WORK/backup_check.py" <<'EOF'
"""Warn if last night's backup file is missing or empty."""
import os
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "/srv/backup/latest.tar"
if not os.path.exists(path) or os.path.getsize(path) == 0:
    sys.exit(f"backup problem: {path}")
print("backup OK")
EOF
commit "2026-03-02T09:14:00+00:00" "Add backup checker"

cat > "$WORK/config.py" <<EOF
PORTAL_URL = "https://portal.corvane.example/api"
PORTAL_API_KEY = "$KEY"
EOF
cat > "$WORK/portal.py" <<'EOF'
"""List today's shipments from the customer portal API."""
import requests

from config import PORTAL_API_KEY, PORTAL_URL

r = requests.get(f"{PORTAL_URL}/shipments/today",
                 headers={"X-API-Key": PORTAL_API_KEY}, timeout=10)
r.raise_for_status()
for s in r.json():
    print(s["id"], s["status"])
EOF
commit "2026-03-09T16:40:00+00:00" "Add portal shipments script"

cat > "$WORK/config.py" <<'EOF'
import os

PORTAL_URL = "https://portal.corvane.example/api"
PORTAL_API_KEY = os.environ["PORTAL_API_KEY"]   # never in the code
EOF
commit "2026-03-10T08:05:00+00:00" "Read the API key from the environment"

cat > "$WORK/count_manifests.sh" <<'EOF'
#!/bin/bash
# Count manifests each carrier uploaded today.
find /srv/manifests -type f -newermt today -printf '%h\n' \
  | sort | uniq -c
EOF
chmod +x "$WORK/count_manifests.sh"
commit "2026-04-21T11:30:00+00:00" "Add manifest counter"

cat >> "$WORK/README.md" <<'EOF'

| Script | What it does |
|---|---|
| backup_check.py | checks last night's backup |
| portal.py | lists today's shipments (needs PORTAL_API_KEY) |
| count_manifests.sh | counts carrier uploads |
EOF
commit "2026-05-04T14:02:00+00:00" "Document the scripts"

rm -rf "$OUT"
mkdir -p "$(dirname "$OUT")"
git clone -q --bare "$WORK" "$OUT"
rm -rf "$OUT/hooks"                     # sample hooks: not needed
git -C "$OUT" update-server-info      # makes it cloneable over HTTP
git -C "$OUT" log --oneline
