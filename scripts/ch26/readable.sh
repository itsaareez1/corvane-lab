#!/bin/bash
# readable.sh FILE PASSPHRASE NETWORK: how much of a recording can
# somebody read who knows the network's passphrase?
ts() { tshark -r "$1" -o wlan.enable_decryption:TRUE \
  -o "uat:80211_keys:\"wpa-pwd\",\"$2:$3\"" "${@:4}" 2>/dev/null; }
ap=$(tshark -r "$1" -Y "wlan.fc.type_subtype == 8" -T fields \
  -e wlan.bssid -e wlan.ssid 2>/dev/null |
  grep "$(printf %s "$3" | xxd -p)" | cut -f1 | sort -u | head -1)
echo "encrypted data frames: $(ts "$@" \
  -Y "wlan.bssid == $ap && wlan.fc.type == 2 && wlan.fc.protected == 1 \
      && wlan.fc.type_subtype != 44" | wc -l)"
echo "readable requests:     $(ts "$@" -Y http.request | wc -l)"
ts "$@" -Y http.request -T fields -e http.file_data | head -1 | xxd -r -p
echo
