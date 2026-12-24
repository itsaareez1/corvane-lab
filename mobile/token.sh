#!/bin/bash
# The session of the lab phone's app, in your hands:
#   token.sh save       copy it out of the phone
#   token.sh login D-9001   sign in without the app
#   token.sh refresh    ask the server for a new access token with it
cd "$(dirname "$0")" && source env.sh
if [ "$1" = login ]; then
  PIN=$(sed -n "s/^PINS.*\"$2\": \"\([0-9]*\)\".*/\1/p" server/server.py)
  ./api.sh POST /v1/login "{\"driver\": \"$2\", \"pin\": \"$PIN\"}" |
    jq -r '"access \(.access)\nrefresh \(.refresh)"' > .phone/token
  echo "saved: $(cut -c 1-22 .phone/token | tr '\n' ' ')"; exit; fi
if [ "$1" = refresh ]; then
  R=$(grep refresh .phone/token | cut -d' ' -f2)
  ./api.sh POST /v1/refresh "{\"refresh\": \"$R\"}"
  exit; fi
adb shell su 0 cat /data/data/example.corvane.driver/shared_prefs/session.xml |
  sed -n 's/.*name="\(access\|refresh\)">\(.*\)<.*/\1 \2/p;
          s/.*name="\([a-z]*\)">\(.*\)<.*/\1 \2/p' | sort -u |
  grep -E "^(access|refresh) " > .phone/token
[ -s .phone/token ] && echo "saved: $(cut -c 1-22 .phone/token | tr '\n' ' ')" ||
  echo "no session on the phone"
