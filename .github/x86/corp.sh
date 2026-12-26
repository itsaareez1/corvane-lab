#!/bin/bash
# Chapters 23 to 25: the internal network. The Windows server of
# Chapters 24 and 25 isn't here.
. "$(dirname "$0")/lib.sh"
C23="-f compose.yaml -f compose.ch23.yaml"

ch23() {
  docker compose $C23 up -d --build
  docker cp ../scripts/ch23/. kali-corp:/root/ch23/
  docker cp ../scripts/ch23/. kali:/root/ch23/
}
ch24() {
  docker compose $C23 -f compose.ch24.yaml up -d --build rep01 bkp01
  ../scripts/ch24/hosts-setup.sh > /dev/null 2>&1
  docker cp ../scripts/ch24/. kali-corp:/root/ch24/
}
ch25() {
  docker compose $C23 -f compose.ch25.yaml up -d --build dc01 file01 \
    ws01 kali-corp
  docker cp ../scripts/ch25/. kali-corp:/root/ch25/
}

stage ch23 ch23 setup && chk ch23 300 ../scripts/ch23/check.sh
stage ch24 ch24 setup && chk ch24 300 ../scripts/ch24/check.sh
stage ch25 ch25 setup && chk ch25 600 ../scripts/ch25/check.sh
finish
