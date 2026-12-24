#!/bin/bash
# auth.sh a|b|key: prints the header for a request, for use inside
# $( ). The secret goes into the request and not onto the screen.
if [ "$1" = key ]; then
  acc=$(dirname "$0")/CORV-2028-01/admin/test-accounts.txt
  echo "X-API-Key: $(awk -F'\t' '$1=="key"{print $3}' "$acc")"
else
  echo "Authorization: Bearer $(cat ~/.corv28/tok-$1)"
fi
