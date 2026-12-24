#!/bin/bash
# token.sh CLIENT.json: get an access token for a test client, with
# the client credentials grant, and print it. LAB ONLY.
set -eu
id=$(jq -r .client_id "$1"); secret=$(jq -r .client_secret "$1")
curl -s -u "$id:$secret" -d grant_type=client_credentials \
  https://api.corvane.example/v2/oauth/token | jq -r .access_token
