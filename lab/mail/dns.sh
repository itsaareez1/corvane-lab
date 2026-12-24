#!/bin/sh
# dns.sh start|1|2: serve the zones as they are (1) or as planned (2).
if [ "$1" = start ]; then
  [ -f /zones/corvane.example.zone ] || cp /mail/zones/* /zones/
  exec nsd -c /mail/nsd.conf -d
fi
cp /mail/zones/* /zones/
[ "$1" = 2 ] && cp /mail/zones-v2/* /zones/
