#!/bin/sh
# Send one GMP (Greenbone Management Protocol) command to gvmd, using
# the gvm-cli tool from Greenbone's gvm-tools container.
#   ./gmp.sh '<get_version/>'
# The lab-only admin password is in .admin-password (not in the book).
cd "$(dirname "$0")" || exit 1
exec docker compose --progress quiet -p greenbone \
  -f compose.upstream.yaml -f compose.corvane.yaml \
  run --rm --no-deps -T gvm-tools gvm-cli \
  --gmp-username admin --gmp-password "$(cat .admin-password)" \
  socket --socketpath /run/gvmd/gvmd.sock --xml "$1"
