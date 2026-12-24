#!/bin/bash
# Sam's rig, from your own computer.
#   rig.sh look            what the belt really does (your eyes)
#   rig.sh green           press the green button: start again
#   rig.sh harden          BeltLink with passwords; no orders by MQTT
#   rig.sh guard RULES     restart the filter, e.g.  guard allow 1 2 3 4
#   rig.sh reset           everything as at the beginning
cd "$(dirname "$0")/../../lab" || exit
export GUARD="deny 5 6 15 16"
C="docker compose -p corvane-rig -f compose.ch34.yaml"
look() {
  docker exec plc-sim01 python3 -c '
import json
b = json.load(open("/tmp/belt.json"))
w = {0: "", 3: "   RED LAMP: motor too hot", 7: "   RED LAMP: fault 7"}
s = "stands still" if b["v"] < 0.5 else "runs at %.2f m/s" % (b["v"] / 100)
print("the belt", s + w[b["fault"]])'
}
case "$1" in
  look) look ;;
  green) docker exec plc-sim01 touch /tmp/green; sleep 5; look ;;
  harden)
    docker exec beltlink01 sh -c '
      head -c 12 /dev/urandom | base64 > /tmp/hardened'
    docker restart beltlink01 > /dev/null; sleep 3
    echo "BeltLink restarted with passwords" ;;
  guard)
    shift; GUARD="$*" $C up -d guard01 > /dev/null 2>&1
    sleep 1; echo "guard: $*" ;;
  reset) $C up -d --force-recreate -t 1 plc-sim01 beltlink01 guard01 \
      panel-sim01 > /dev/null 2>&1; sleep 4; look ;;
  *) sed -n '2,8s/^# *//p' "$0" ;;
esac
