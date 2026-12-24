#!/bin/bash
# Chapter 27, on the host. Load the rules and records from before (1)
# or after (2) a change, and restart the servers that use them.
#   change.sh rules 1|2    the mail rules on mx01
#   change.sh dns 1|2      the zones on maildns
case "$1" in
  rules) docker exec mx01 bash /mail/rules.sh "$2"
         docker restart -t 1 mx01 >/dev/null ;;
  dns)   docker exec maildns sh /mail/dns.sh "$2"
         docker restart -t 1 maildns mx01 mx02 >/dev/null ;;
  *)     sed -n 2,5p "$0"; exit 1 ;;
esac
for m in mx01 mx02; do
  until docker exec $m python3 -c "import socket
for p in (25, 8025, 11332):
    socket.create_connection(('127.0.0.1', p), 1)" 2>/dev/null
  do sleep 0.5; done
done
echo "$1: version $2 loaded"
