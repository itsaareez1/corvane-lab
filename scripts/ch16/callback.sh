#!/bin/bash
# callback.sh: hand an ID token to the portal's /admin/callback, as
# the IdP's self-submitting form does, with a fresh state from
# /admin/login. Any session the portal starts is saved in cb.jar.
#   ./callback.sh TOKEN
# Prints the status, the redirect and any error. LAB ONLY.
P=https://portal.corvane.example
rm -f cb.jar
curl -s -c cb.jar -o /dev/null $P/admin/login
state=$(awk '/admin_state/ {print $7}' cb.jar)
code=$(curl -s -b cb.jar -c cb.jar -o cb.out \
  -w '%{http_code} %{redirect_url}' \
  --data-urlencode "id_token=$1" --data-urlencode "state=$state" \
  $P/admin/callback)
err=$(grep -o '"error":"[^"]*"' cb.out)
echo "${code% }${err:+ $err}"
