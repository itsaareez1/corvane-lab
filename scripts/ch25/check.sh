#!/bin/bash
# Chapter 25: is the lab ready? Run on the host.
p() { if eval "$2" >/dev/null 2>&1; then echo "PASS $1"
      else echo "FAIL $1"; fi; }
for h in fw-core01 dc01 file01 ws01 kali-corp; do
  p "$h is running" "docker ps --format '{{.Names}}' | grep -qx $h"
done
p "dc01 holds the filled domain" \
  "docker logs dc01 2>&1 | grep -q 'users.*loaded'"
p "file01 has joined it" \
  "docker logs file01 2>&1 | grep -q 'is ready'"
p "kali-corp finds the domain in DNS" \
  "docker exec kali-corp dig +short dc01.corp.corvane.example | grep -q ."
p "the chapter's tools are on kali-corp" \
  "docker exec kali-corp which kinit smbclient bloodhound-ce-python"
