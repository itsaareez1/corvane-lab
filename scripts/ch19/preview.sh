#!/bin/bash
# preview.sh 'TEXT': asks the portal to preview TEXT as the "shipment
# delayed" email, signed in as Bea (bea.jar), and prints the preview.
# Nothing is saved or sent. LAB ONLY.
jq -n --arg t "$1" '{delayed: $t}' |
  curl -s -b bea.jar --json @- \
    https://portal.corvane.example/api/company/notifications/preview |
  jq -r '.preview // .error'
