#!/bin/bash
# priya-commit.sh: Priya's small change to the portal at 11:40, which
# runs the portal's workflow (tests, then a release). Run it from
# corvane-lab/lab on your computer: ../scripts/ch22/priya-commit.sh
# It signs in as Priya with her lab password. LAB ONLY.
set -eu
docker exec -i ci-git sh -c '
pw=$(jq -r ".users[] | select(.username == \"priya\") | .password")
A="https://git.lab.test/api/v1/repos/corvane/portal/contents/README.md"
sha=$(curl -fsS -u "priya:$pw" "$A" | jq -r .sha)
new=$(curl -fsS -u "priya:$pw" "$A" | jq -r .content | base64 -d |
  sed "s/^Questions: Priya Nandakumar.\$/Questions: Priya Nandakumar (priya@corvane.example)./" | base64 -w0)
curl -fsS -u "priya:$pw" -X PUT -H "Content-Type: application/json" "$A" \
  -d "{\"sha\": \"$sha\", \"content\": \"$new\", \"message\": \"README: contact address\"}" |
  jq -r ".commit.sha[0:7] + \" \" + .commit.message"' < ci/seed/accounts.json
