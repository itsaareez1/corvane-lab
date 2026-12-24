#!/bin/sh
# Start the DNS server in the background, then the web and WHOIS
# services in the foreground (their requests go to "docker logs").
nsd -c /etc/nsd/nsd.conf -d &
exec python3 -u /srv/inet/server.py
