#!/bin/bash
# The lab, from your own computer.
#   cora.sh start [1.3|1.4|2.0]   Cora as new, in this version
#   cora.sh vouchers              the vouchers Cora has sent
#   cora.sh outbox                the emails Cora has sent
#   cora.sh carrier new|old       Nordfrakt changes its tool, or not
#   cora.sh sent                  what Nordfrakt's server was told
#   cora.sh stop                  switch everything off
cd "$(dirname "$0")/../../lab" || exit
C="docker compose -p corvane-ai -f compose.ch35.yaml"
show() { docker exec "$1" sh -c "cat $2 2>/dev/null || echo nothing"; }
case "$1" in
  start)
    export CORA=${2:-1.3}
    $C up -d > /dev/null 2>&1
    $C up -d --force-recreate -t 1 assist01 carrier01 > /dev/null 2>&1
    until docker logs assist01 2>&1 | grep -q "pages loaded" &&
      docker exec kali-ai curl -sf http://llm01:8000/health \
        > /dev/null; do sleep 1; done
    echo "Cora $CORA is ready" ;;
  vouchers) show assist01 /tmp/cora/vouchers.jsonl ;;
  outbox) show assist01 /tmp/cora/outbox.jsonl ;;
  sent) show carrier01 /tmp/carrier.jsonl ;;
  carrier)
    docker exec carrier01 rm -f /tmp/later
    [ "$2" = new ] && docker exec carrier01 touch /tmp/later
    echo "Nordfrakt's tool: ${2:-old}" ;;
  stop) $C stop > /dev/null 2>&1; echo "stopped" ;;
  *) sed -n '2,9s/^# *//p' "$0" ;;
esac
