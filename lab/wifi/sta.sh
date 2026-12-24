#!/bin/bash
# sta.sh FILE: (re)start this client with a wpa_supplicant file.
pkill -x wpa_supplicant; sleep 0.5
wpa_supplicant -B -i wlan0 -c "$1" -f /var/log/wpa.log >/dev/null 2>&1
ip address replace "$IP" dev wlan0
