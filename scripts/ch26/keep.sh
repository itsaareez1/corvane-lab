#!/bin/bash
# keep.sh: the simulator sometimes silences a running access point
# when another device restarts. Bring back any that fell silent.
sleep 2
for a in wap07 wap02 ap-cafe test-ap ap-dispatch; do
  docker exec "$a" bash -c 'f=$(pgrep -a hostapd | grep -o "/etc[^ ]*")
    [ -n "$f" ] && ! iw dev wlan0 info | grep -q channel &&
      bash /wifi/ap.sh "$f"; exit 0'
done
