#!/bin/bash
# Chapter 24: is the lab ready? Run on the host.
p() { if eval "$2" >/dev/null 2>&1; then echo "PASS $1"
      else echo "FAIL $1"; fi; }
for h in fw-core01 kali-corp db01 rep01 bkp01; do
  p "$h is running" "docker ps --format '{{.Names}}' | grep -qx $h"
done
for h in rep01 bkp01; do
  p "$h has booted" "docker exec $h systemctl is-active multi-user.target"
  p "pt-audit logs in to $h with your key" \
    "docker exec kali-corp ssh -o BatchMode=yes $h true"
done
p "reportd is running" "docker exec rep01 systemctl is-active reportd"
p "Trivy's database is on kali-corp" \
  "docker exec kali-corp test -s /root/.cache/trivy/db/trivy.db"
