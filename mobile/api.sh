#!/bin/bash
# Ask the lab's server directly, without the app:
#   api.sh GET /v1/stops                 as nobody
#   api.sh -s GET /v1/stops              with the token saved by token.sh
cd "$(dirname "$0")" && source env.sh
H=(); [ "$1" = -s ] && { shift
  H=(-H "Authorization: Bearer $(grep access .phone/token | cut -d' ' -f2)"); }
curl -s --cacert keys/ca.pem --noproxy '*' "${H[@]}" -X "$1" ${3:+-d "$3"} \
  --resolve app.corvane.example:8443:127.0.0.1 \
  "https://app.corvane.example:8443$2"; echo
