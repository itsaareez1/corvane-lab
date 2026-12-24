#!/usr/bin/env bash
# verify_lab.sh: checks that the Corvane lab is up AND contained.
# Run from the lab folder after "docker compose up -d --build".
# Exit code 0 means every check passed.

set -u
PROBE=corvane-kali      # the Kali image doubles as a test probe
pass=0; fail=0

ok()  { echo "PASS  $1"; pass=$((pass + 1)); }
bad() { echo "FAIL  $1"; fail=$((fail + 1)); }

# expect <should_work|should_fail> <description> <command...>
expect() {
  local want=$1 desc=$2; shift 2
  if "$@" >/dev/null 2>&1; then
    [ "$want" = should_work ] && ok "$desc" || bad "$desc"
  else
    [ "$want" = should_fail ] && ok "$desc" || bad "$desc"
  fi
}

# retry <seconds> <command...>: keep trying until it works or time
# runs out. Juice Shop takes about a minute to start on a fast disk
# and several minutes on a slow one.
retry() {
  local limit=$1; shift
  local end=$((SECONDS + limit))
  until "$@"; do
    [ "$SECONDS" -ge "$end" ] && return 1
    sleep 5
  done
}

# probe <network> <command...>: run a throwaway container there
probe() {
  local net=$1; shift
  docker run --rm --network "$net" "$PROBE" "$@"
}

echo "== 1. Containers running"
for c in kali web01 juiceshop dvwa db01 gateway sftp01; do
  state=$(docker inspect -f '{{.State.Running}}' "$c" 2>/dev/null)
  [ "$state" = true ] && ok "$c is running" || bad "$c is running"
done

echo "== 2. Kali can reach the DMZ targets (waits up to 5 min)"
expect should_work "kali -> web01 10.10.20.15:80" \
  retry 300 docker exec kali nc -z -w 3 10.10.20.15 80
expect should_work "kali -> juiceshop 10.10.20.31:3000" \
  retry 300 docker exec kali nc -z -w 3 10.10.20.31 3000
expect should_work "kali -> dvwa 10.10.20.32:80" \
  retry 300 docker exec kali nc -z -w 3 10.10.20.32 80
expect should_work "kali -> sftp01 10.10.20.22:22" \
  retry 300 docker exec kali nc -z -w 3 10.10.20.22 22

echo "== 3. Segments stay apart"
expect should_fail "kali -/-> db01 10.10.40.30:3306" \
  docker exec kali nc -z -w 3 10.10.40.30 3306
expect should_fail "DMZ host -/-> db01 10.10.40.30:3306" \
  probe corvane_dmz nc -z -w 3 10.10.40.30 3306
expect should_work "servers host -> db01 (DVWA's backend)" \
  probe corvane_servers nc -z -w 3 10.10.40.30 3306

echo "== 4. Targets have no internet"
# Control: the same probes DO work where internet is allowed.
# If this fails, the "no internet" results below mean nothing.
expect should_work "control: attacker net reaches the internet" \
  probe corvane_attacker curl -s -m 8 -o /dev/null https://example.com
for net in corvane_dmz corvane_servers; do
  expect should_fail "$net -/-> internet by IP (1.1.1.1:443)" \
    probe "$net" nc -z -w 4 1.1.1.1 443
  expect should_fail "$net -/-> internet by name" \
    probe "$net" curl -s -m 6 -o /dev/null https://example.com
done

echo "== 5. Targets cannot reach this computer"
# Docker's internal networks still let containers reach the host on
# the network's gateway address. We open a throwaway listener in the
# host's own network (on macOS and Windows that is Docker's Linux VM)
# and see whether a DMZ container can connect to it.
gw=$(docker network inspect corvane_dmz \
  -f '{{range .IPAM.Config}}{{.Gateway}}{{end}}')
gw=${gw:-10.10.20.1}
listener=$(docker run -d --rm --network host "$PROBE" \
  nc -lk 47999 2>/dev/null)
sleep 1
expect should_work "control: listener answers on the host" \
  probe host nc -z -w 3 127.0.0.1 47999
expect should_fail "DMZ host -/-> this computer ($gw:47999)" \
  probe corvane_dmz nc -z -w 3 "$gw" 47999
[ -n "$listener" ] && docker rm -f "$listener" >/dev/null 2>&1

echo "== 6. Nothing published beyond this computer"
exposed=$(docker ps --format '{{.Names}} {{.Ports}}' \
  | grep -E '0\.0\.0\.0:|\[::\]:|:::' || true)
if [ -z "$exposed" ]; then
  ok "all published ports bound to 127.0.0.1"
else
  bad "ports open on all interfaces: $exposed"
fi

echo
echo "Passed: $pass   Failed: $fail"
[ "$fail" -eq 0 ]
