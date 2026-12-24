#!/bin/bash
# Starts the attacker's side: a server that collects files, and Caldera.
python3 /opt/red/collect.py &
cd /usr/share/caldera && exec python3 server.py -E local \
  > /var/log/caldera.log 2>&1
