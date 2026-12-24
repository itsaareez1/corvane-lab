#!/bin/sh
# Greenbone for Chapter 12. Start the Corvane lab first, so the
# corvane_dmz network exists.
#   ./start-greenbone.sh            start it (docker compose up -d)
#   ./start-greenbone.sh ps         any other docker compose command
cd "$(dirname "$0")" || exit 1
[ $# -eq 0 ] && set -- up -d
exec docker compose -p greenbone -f compose.upstream.yaml \
  -f compose.corvane.yaml "$@"
