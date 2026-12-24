#!/bin/bash
# ap.sh FILE: (re)start this access point with a hostapd file. Lines
# "#ip DEVICE ADDRESS" give its networks their addresses.
pkill -x hostapd; pkill -f wms.py; sleep 0.5
hostapd -B -t -f /var/log/hostapd.log "$1" >/tmp/start.log 2>&1 ||
  { tail -3 /tmp/start.log; exit 1; }
sleep 0.5
sed -n 's/^#ip //p' "$1" | while read -r dev ip; do
  ip address replace "$ip" dev "$dev"; done
grep -q '^#wms' "$1" && setsid python3 /wifi/wms.py >/dev/null 2>&1 &
exit 0
