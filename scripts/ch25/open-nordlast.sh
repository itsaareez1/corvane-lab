#!/bin/bash
# Practical lab: Marta lets your laptop, and nothing else, reach
# Nordlast's domain controller. Run on the host. "close" takes the
# rule away again, which is the last step of the lab.
note="CHG-0456 pentest to dc-nl01, ends 2027-04-16"
fw() { docker exec fw-core01 nft "$@"; }
chain="inet $(fw list tables | awk '$2 == "inet" {print $3; exit}') forward"
for h in $(fw -a list chain $chain | grep "$note" | sed 's/.*handle //')
do fw delete rule $chain handle "$h"; done
[ "$1" = close ] && { echo "closed"; exit; }
fw insert rule $chain ip saddr 10.10.30.99 ip daddr 10.10.40.80 \
  tcp dport '{ 53, 445, 636 }' accept comment "\"$note\""
echo "open: 10.10.30.99 to 10.10.40.80"
