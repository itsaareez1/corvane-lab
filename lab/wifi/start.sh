#!/bin/bash
# Chapter 26: wait for a radio, then be an access point or a client.
until iw dev 2>/dev/null | grep -q "Interface wlan0"; do sleep 0.3; done
ip link set lo up
ip link set wlan0 down; ip link set wlan0 address "$MAC"
mkdir -p /etc/ap; cp /wifi/ap/* /etc/ap/; cp /wifi/sta/* /etc/
case "$ROLE" in
ap)
  [ "$CONF" = wap02.conf ] && bash /wifi/pki.sh
  bash /wifi/ap.sh "/etc/ap/$CONF" && echo "$HOSTNAME is on the air" ;;
sta)
  until [ -s /pki/ca.pem ]; do sleep 0.5; done; sleep 1
  bash /wifi/sta.sh "/etc/$CONF"
  [ "$TALK" = scan ] && exec python3 /wifi/scanner.py ;;
esac
exec sleep infinity
