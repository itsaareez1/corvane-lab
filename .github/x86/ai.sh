#!/bin/bash
# Chapter 35: the local language model and its assistant. No graphics
# card on the runner, so the model answers slowly.
. "$(dirname "$0")/lib.sh"

ch35() {
  earlier net
  ai/fetch35.sh
  docker compose -p corvane-ai -f compose.ch35.yaml build
  ( cd ../scripts/ch35 && ./cora.sh start 1.3 )
}

lab ch35 900 ../scripts/ch35/check.sh
finish
