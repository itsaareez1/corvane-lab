#!/usr/bin/env bash
# Chapter 23: check the internal network is up. Run it from
# corvane-lab/lab on the host. Every line should say PASS.
set -u
ok() { if eval "$2" >/dev/null 2>&1; then echo "PASS $1"; else echo "FAIL $1"; fi; }
for c in fw-core01 sw-core01 jump01 nms01 dc01 file01 db01-route \
         siem01 ws01 seg-rx kali-corp vpn01; do
  ok "$c is running" "[ \$(docker inspect -f '{{.State.Running}}' $c) = true ]"
done
ok "fw-core01 has its rule set" \
   "docker exec fw-core01 nft list chain inet filter forward | grep -q Brannstad"
ok "kali-corp routes through fw-core01" \
   "docker exec kali-corp ip route | grep -q 'via 10.10.30.254'"
ok "dc01 answers LDAP" \
   "docker exec dc01 bash -c 'exec 3<>/dev/tcp/127.0.0.1/389'"
ok "vpn01 has loaded the supplier tunnel" \
   "docker exec vpn01 swanctl --list-conns | grep -q tidewell-support"
