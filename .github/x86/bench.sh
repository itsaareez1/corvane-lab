#!/bin/bash
# Chapters 31 to 34: the bench container and the belt rig.
. "$(dirname "$0")/lib.sh"
B="docker compose -p corvane-bench -f compose.ch31.yaml"

ch31() {
  $B build
  ./vr/fetch.sh
  $B up -d
  ( cd ../scripts/ch31 && ./reset.sh )
}
ch32() {
  ./vr/fetch32.sh
  $B -f compose.ch32.yaml up -d
  ( cd ../scripts/ch32 && ./reset.sh )
}
ch33() {
  $B -f compose.ch33.yaml up -d --build
  ( cd ../scripts/ch33 && ./reset.sh )
}
ch34() {
  docker compose build kali                       # from earlier chapters
  $B -f compose.ch34-bench.yaml up -d --build
  docker compose -p corvane-rig -f compose.ch34.yaml up -d --build
  ( cd ../scripts/ch34 && ./reset.sh )
}

for c in 31 32 33 34; do
  stage ch$c ch$c setup && chk ch$c 120 ../scripts/ch$c/check.sh
done
finish
