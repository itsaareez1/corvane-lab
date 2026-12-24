#!/bin/bash
# join.sh NAME PASSPHRASE ADDRESS: join a network as a visitor would,
# to see what its devices can reach. listen.sh switches back.
ip link set wlan0 down; iw dev wlan0 set type managed
ip link set wlan0 up; pkill -x wpa_supplicant
cat > /run/join.conf <<C
ctrl_interface=/run/wpa
sae_pwe=2
network={
  ssid="$1"
  key_mgmt=WPA-PSK SAE
  psk="$2"
  ieee80211w=1
  scan_freq=2437
}
C
wpa_supplicant -B -i wlan0 -c /run/join.conf >/dev/null
ip address replace "$3" dev wlan0
for i in $(seq 20); do sleep 0.5
  wpa_cli -p /run/wpa status | grep -q =COMPLETED && break; done
wpa_cli -p /run/wpa status | grep -E "^(ssid|key_mgmt|wpa_state)"
