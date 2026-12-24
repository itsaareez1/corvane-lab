#!/bin/bash
# The detection drill of section 26.8. An access point that isn't
# Corvane's uses the name CORVANE-STAFF for a few seconds, and wap07
# drops a scanner twenty times. Starts after five seconds. "stop" ends it.
if [ "$1" = stop ]; then docker exec ap-dispatch pkill -x hostapd; exit; fi
sleep 5
docker exec wap07 bash -c 'for i in $(seq 20); do
  hostapd_cli -p /run/hostapd -i wlan0 deauthenticate \
    02:a1:00:00:07:01 >/dev/null; done'
docker exec ap-dispatch bash /wifi/ap.sh /etc/ap/drill.conf
echo "drill running"
