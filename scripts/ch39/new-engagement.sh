#!/bin/bash
# new-engagement.sh: create a private working folder for one
# engagement and record when, where and with what it started.
# Usage: new-engagement.sh ENGAGEMENT-ID
set -euo pipefail
id=${1:?usage: new-engagement.sh ENGAGEMENT-ID}
case $id in
  *[!A-Za-z0-9-]*) echo "use letters, digits and - only" >&2; exit 1 ;;
esac
base=$HOME/engagements/$id
if [ -e "$base" ]; then
  echo "$base already exists" >&2; exit 1
fi
umask 077                     # nobody else may read engagement data
mkdir -p "$base"/{admin,scope,notes,logs,report}
mkdir -p "$base"/evidence/{raw,screenshots}
{
  echo "engagement: $id"
  echo "created:    $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "tester:     $(whoami)@$(hostname)"
  echo "addresses:  $(hostname -I)"
} > "$base/notes/00-start.txt"
{
  uname -srm
  nmap --version | head -1
  openssl version
  hydra -h 2>&1 | head -1 | cut -d' ' -f1,2
} > "$base/notes/01-tools.txt" || true   # hydra -h exits with 255
echo "created $base"
