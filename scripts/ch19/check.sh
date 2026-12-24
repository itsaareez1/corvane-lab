#!/bin/bash
# check.sh HOST [PORT]: uses the support carrier check, signed in as
# the support test account (staff.jar, from oidc-signin.py), and
# prints its result. LAB ONLY.
jq -n --arg h "$1" --argjson p "${2:-443}" '{host: $h, port: $p}' |
  curl -s -b staff.jar --json @- \
    https://portal.corvane.example/api/admin/tools/carrier-check |
  jq -r '.result // .error'
