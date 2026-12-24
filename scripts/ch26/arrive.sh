#!/bin/bash
# arrive.sh DEVICE...: devices leave the Wi-Fi and join it again, as
# they do when a shift begins. A full login, nothing remembered. Waits
# five seconds first, so that you can start listening.
sleep 5
for d in "$@"; do
  for c in disconnect pmksa_flush; do
    docker exec "$d" wpa_cli -p /run/wpa $c >/dev/null; done
  sleep 0.5; docker exec "$d" wpa_cli -p /run/wpa reconnect >/dev/null
done
