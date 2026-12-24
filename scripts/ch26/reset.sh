#!/bin/bash
# A fresh start for Chapter 26: new containers, new radios, your files
# on the test laptop. Takes about 20 seconds.
cd "$(dirname "$0")/../../lab" || exit
docker compose -p corvane-wifi -f compose.ch26.yaml up -d \
  --force-recreate >/dev/null 2>&1
../scripts/ch26/radios.sh up
docker cp -q ../scripts/ch26/. kali-wifi:/root/ch26/
sleep 6; ../scripts/ch26/check.sh | grep -v PASS || echo "all ready"
