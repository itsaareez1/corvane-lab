#!/bin/bash
# Chapter 24: try reportd-hardened.conf in full. The lab's rep01 has
# too few rights to use every setting, so this starts a throwaway copy
# with all of them and no network, tests it, and removes it.
set -eu
cd "$(dirname "$0")"
docker run -d --name rep01-test --privileged --cgroupns private \
  --tmpfs /run --tmpfs /run/lock --network none corvane-rep01 >/dev/null
trap 'docker rm -f rep01-test >/dev/null' EXIT
sleep 5
d=/etc/systemd/system/reportd.service.d
docker exec rep01-test mkdir -p $d
docker cp -q reportd-hardened.conf rep01-test:$d/hardening.conf
docker exec rep01-test bash -c '
  systemctl daemon-reload; systemctl restart reportd; sleep 1
  echo "reportd is $(systemctl is-active reportd), running as" \
    "$(ps -o user:12= -C reportd)"
  curl -s localhost:8081
  systemd-analyze security reportd --no-pager | tail -1
  systemd-run -q --wait --pipe -p ProtectSystem=strict \
    touch /etc/test 2>&1 || true'
