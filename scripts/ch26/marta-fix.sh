#!/bin/bash
# Marta's change CHG-0458: version 2 of both access points and of the
# devices that use them. The dispatch desk's own access point goes.
ap()  { docker exec "$1" bash /wifi/ap.sh "/etc/ap/$1$2.conf"; }
sta() { docker exec "$1" bash /wifi/sta.sh "/etc/$1$2.conf"; }
v=${1:--v2}; [ "$v" = undo ] && v=
ap wap07 $v; ap wap02 $v
docker exec ap-dispatch pkill -x hostapd
[ -z "$v" ] && docker exec ap-dispatch bash /wifi/ap.sh /etc/ap/dispatch.conf
for s in scan07 visitor conv-panel lt-kmoen; do sta $s $v; done
[ -n "$v" ] && docker exec ph-lheide pkill -x wpa_supplicant ||
  sta ph-lheide ""
"$(dirname "$0")/keep.sh"; sleep 2
[ -n "$v" ] && echo "CHG-0458 done" || echo "version 1 is back"
