#!/bin/bash
# Chapter 37: the exercise network with Wazuh. Only the lab's start and
# the chapter's check; the chapter's night isn't played.
. "$(dirname "$0")/lib.sh"

ch37() {
  # Images that earlier chapters leave behind.
  docker compose -f compose.yaml -f compose.ch23.yaml build
  docker compose -p corvane-bench -f compose.ch31.yaml build
  docker compose -p corvane-bench -f compose.ch31.yaml \
    -f compose.ch34-bench.yaml build
  ( cd ../scripts/ch37 && timeout 2400 ./blue.sh start )
}

stage ch37 ch37 setup &&
  chk ch37 600 docker exec -w /root/ch37 kali-blue ./check.sh
finish
