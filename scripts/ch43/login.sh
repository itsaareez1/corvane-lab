#!/bin/bash
# login.sh a|b: sign in to the portal's test copy with test account
# a or b and keep the session token in ~/.corv28. Prints no secret.
set -e
who=${1:?usage: login.sh a|b}
acc=$(dirname "$0")/CORV-2028-01/admin/test-accounts.txt
mail=$(awk -F'\t' -v w="$who" '$1==w{print $2}' "$acc")
pass=$(awk -F'\t' -v w="$who" '$1==w{print $3}' "$acc")
mkdir -p ~/.corv28 && chmod 700 ~/.corv28
out=$(curl -s -H 'Content-Type: application/json' \
  -d "{\"email\":\"$mail\",\"password\":\"$pass\"}" \
  http://10.43.0.10:8080/api/login)
echo "$out" | jq -r .token > ~/.corv28/tok-$who
echo "signed in as $mail, customer $(echo "$out" | jq -r .customer)"
