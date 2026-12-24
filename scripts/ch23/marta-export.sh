#!/usr/bin/env bash
# Chapter 23: what Marta sends you, the export of fw-core01's rule set,
# as text with rule handles and as JSON. Copies both into kali-corp's
# /root/ch23. Run it from corvane-lab/lab on the host.
set -eu
docker exec fw-core01 nft -a list ruleset \
  | docker exec -i kali-corp sh -c 'cat > /root/ch23/fw-core01.nft'
docker exec fw-core01 nft -j list ruleset \
  | docker exec -i kali-corp sh -c 'cat > /root/ch23/fw-core01.json'
docker exec kali-corp sh -c 'cd /root/ch23 && wc -c fw-core01.nft fw-core01.json'
