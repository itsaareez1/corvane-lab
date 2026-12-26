#!/bin/bash
# Chapter 35: the local language model and its assistant. No graphics
# card on the runner, so the model answers slowly.
. "$(dirname "$0")/lib.sh"

ch35() {
  docker compose -f compose.yaml -f compose.ch23.yaml build  # earlier chapters
  ai/fetch35.sh
  docker compose -p corvane-ai -f compose.ch35.yaml build
  ( cd ../scripts/ch35 && ./cora.sh start 1.3 )
}

stage ch35 ch35 setup && chk ch35 900 ../scripts/ch35/check.sh
finish
