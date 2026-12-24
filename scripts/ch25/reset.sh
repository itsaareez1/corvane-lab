#!/bin/bash
# Put dc01 back to the domain as the chapter starts, then let file01
# join it again. Run from corvane-lab/lab.
dc() { docker compose -f compose.yaml -f compose.ch23.yaml \
         -f compose.ch25.yaml "$@"; }
docker rm -f dc01 >/dev/null
docker volume rm corvane_dc01-ch25 >/dev/null
dc up -d --no-deps dc01 2>/dev/null
ready() { until docker logs "$1" 2>&1 | grep -q "is ready"
          do sleep 2; done; }
ready dc01
dc up -d --no-deps --force-recreate file01 2>/dev/null
ready file01
docker exec kali-corp rm -rf /root/ch25/tier0.txt /root/ch25/sysvol
echo "dc01 is back at the start"
