#!/bin/bash
# Chapter 27, on the host: empty the lab mailboxes, delete campaigns,
# load the rules and records from before the change, copy the files.
cd "$(dirname "$0")" || exit
docker cp -q . kali-mail:/root/ch27/ && docker cp -q . outside:/root/ch27/
docker exec kali-mail python3 campaign.py delete
for m in mx01 mx02; do docker exec $m sh -c 'rm -rf /srv/mail/*'; done
docker exec mx01 bash /mail/rules.sh 1
./change.sh dns 1
