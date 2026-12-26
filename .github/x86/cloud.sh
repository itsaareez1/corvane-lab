#!/bin/bash
# Chapter 28: the made-up cloud account.
. "$(dirname "$0")/lib.sh"

ch28() {
  docker compose -p corvane-cloud -f compose.ch28.yaml up -d
  ../scripts/ch28/reset.sh > /dev/null 2>&1
}

lab ch28 300 ../scripts/ch28/check.sh
finish
