#!/bin/bash
# apply.sh test-ap|test-sta FILE: load your own configuration into your
# test access point or your test phone (practical lab).
f=/etc/mine-$(basename "$2"); docker cp -q "$2" "$1:$f"
case "$1" in
  test-ap)  docker exec "$1" bash /wifi/ap.sh "$f" ;;
  test-sta) docker exec "$1" bash /wifi/sta.sh "$f" ;;
  *) echo "only for test-ap and test-sta"; exit 1 ;;
esac && "$(dirname "$0")/keep.sh" && echo "$1 runs $(basename "$2")"
