#!/bin/bash
# Chapter 37: the exercise network with Wazuh. Only the lab's start and
# the chapter's check; the chapter's night isn't played.
. "$(dirname "$0")/lib.sh"

ch37() {
  # Images that earlier chapters leave behind.
  earlier net
  docker compose -p corvane-bench -f compose.ch31.yaml build
  docker compose -p corvane-bench -f compose.ch31.yaml \
    -f compose.ch34-bench.yaml build
  # Of Chapter 36's downloads, this lab's image copies one file:
  # MITRE's ATT&CK data. Chapter 36's exercise itself isn't run here.
  curl -fsSL --create-dirs -o emu/files/enterprise-attack-20.1.json \
    https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack-20.1.json
  ( cd ../scripts/ch37 && timeout 2400 ./blue.sh start )
}

lab ch37 600 docker exec -w /root/ch37 kali-blue ./check.sh
finish
