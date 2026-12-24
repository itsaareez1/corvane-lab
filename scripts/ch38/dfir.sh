#!/bin/bash
# The analysis machine of Chapter 38, from your own computer.
#   dfir.sh start    the container kali-dfir and, the first time, the
#                    template of the workstation (one minute)
#   dfir.sh week     play the workstation's week and take the evidence
#                    (about 16 to 20 minutes; needed once)
#   dfir.sh stop     switch off; the evidence is kept
#   dfir.sh reset    switch off and throw everything away
cd "$(dirname "$0")/../../lab" || exit
C="docker compose -p corvane-dfir -f compose.ch38.yaml"
case "$1" in
  start)
    ls dfir/dl/debian-13-genericcloud-amd64-*.qcow2 > /dev/null 2>&1 ||
      { echo "Run lab/dfir/fetch38.sh first (346 MB)."; exit 1; }
    $C up -d > /tmp/dfir.log 2>&1 || { tail -3 /tmp/dfir.log; exit 1; }
    docker exec kali-dfir test -s /vm/base.qcow2 ||
      docker exec kali-dfir /opt/dfir/mkbase.sh
    docker exec kali-dfir bash -c 'cp -r /opt/ch38/. /root/ch38/
      cp /opt/dfir/samples/glyphd /root/ch38/practice/
      ln -sfn /vm/evidence /root/ch38/evidence'
    docker exec kali-dfir test -s /vm/evidence/SHA256SUMS ||
      echo "No evidence yet: run dfir.sh week once."
    echo "kali-dfir is up" ;;
  week) docker exec kali-dfir /opt/dfir/mkweek.sh ;;
  stop) docker exec kali-dfir det stop > /dev/null 2>&1
        $C down -t 1 > /dev/null 2>&1; echo "stopped" ;;
  reset) $C down -v -t 1 > /dev/null 2>&1; echo "everything removed" ;;
  *) sed -n '2,9p' "$0" ;;
esac
