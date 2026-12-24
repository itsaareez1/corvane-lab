#!/bin/bash
# bt-listen.sh: ask the second virtual adapter to look for Bluetooth
# Low Energy devices, and show what they say about themselves.
docker exec bt-lab bash -c '
  for s in off on; do
    timeout 2 btmgmt --index 1 power $s </dev/null >/dev/null 2>&1; done
  timeout 4 btmon >/tmp/m 2>&1 & sleep 1
  sleep 2 | timeout 3 btmgmt --index 1 find -l >/dev/null 2>&1; sleep 1
  grep -A14 "LE Advertising Report" /tmp/m |
    grep -E "Event type|Address:|Name|TX power"' | sed 's/^ */  /'
