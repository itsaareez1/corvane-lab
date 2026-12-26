#!/bin/bash
# Chapters 39 to 43: the paperwork chapters. Their containers have no
# network. Only the last line of each check is shown.
. "$(dirname "$0")/lib.sh"

box() { docker run -d --name "$1" --hostname kali --network none \
          corvane-kali sleep infinity; }
last() { # last NAME FOLDER COMMAND: run it there, show its last line
  local out rc
  out=$(docker exec -w "/root/$2" "$1" sh -c "$3" 2>&1); rc=$?
  note "$3: $(echo "$out" | tail -1 | cut -c1-100)"
  return $rc
}

ch39() {
  docker compose build kali                       # from earlier chapters
  docker run -d --name kali39 --hostname kali --network none \
    --cap-add NET_ADMIN --cap-add NET_RAW corvane-kali sleep infinity
  into kali39 ch39
  running kali39
  note "kali39 runs without a network"
}
ch40() {
  box kali40; into kali40 ch40
  last kali40 ch40 "python3 selftest.py"
  last kali40 ch40 "./check.py"
}
ch41() {
  box kali41; into kali41 ch40 ch41
  # A fresh copy: the three results are written, and the check then
  # lists the 62 open findings that the chapter has the reader map by hand.
  last kali41 ch41 "./map.py --write"
  last kali41 ch41 "./ssr.py --write"
  last kali41 ch41 "./deliver.py"
  local out
  out=$(docker exec -w /root/ch41 kali41 ./check41.py 2>&1 | tail -n 1)
  note "./check41.py on a fresh copy: $out"
  [ "$out" = "62 things to fix." ]
}
ch42() {
  box kali42; into kali42 ch42; running kali42
  note "kali42 runs without a network"
}
ch43() {
  docker compose -f compose.ch43.yaml up -d
  into kali43 ch39 ch40 ch43
  local n
  n=$(docker compose -f compose.ch43.yaml ps --status running -q | wc -l)
  note "$n of $(docker compose -f compose.ch43.yaml config --services |
    wc -l) containers of the range are running"
  [ "$n" -eq "$(docker compose -f compose.ch43.yaml config --services | wc -l)" ]
}

for c in 39 40 41 42 43; do stage ch$c ch$c; done
finish
