#!/bin/bash
# Chapter 26: is the lab ready? Run on the host.
p() { if eval "$2" >/dev/null 2>&1; then echo "PASS $1"
      else echo "FAIL $1"; fi; }
p "kali-wifi has a radio" "docker exec kali-wifi iw dev wlan0 info"
for a in wap07 wap02 ap-dispatch ap-cafe test-ap; do
  p "$a is on the air" "docker exec $a hostapd_cli -p /run/hostapd \
     status | grep -q state=ENABLED"
done
for s in scan07 visitor conv-panel lt-kmoen ph-lheide test-sta; do
  p "$s has joined its network" \
    "docker exec $s wpa_cli -p /run/wpa status | grep -q =COMPLETED"
done
