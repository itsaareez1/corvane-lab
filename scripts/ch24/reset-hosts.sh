#!/bin/bash
# Put rep01 and bkp01 back to their starting state. Run on the host.
set -e
cd "$(dirname "$0")/../../lab"
docker compose -f compose.yaml -f compose.ch23.yaml -f compose.ch24.yaml \
  up -d --no-deps --force-recreate rep01 bkp01 2>/dev/null
sleep 5
../scripts/ch24/hosts-setup.sh
