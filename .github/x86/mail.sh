#!/bin/bash
# Chapter 27: the closed mail lab.
. "$(dirname "$0")/lib.sh"

ch27() {
  docker compose --profile ch10 build kali inet   # from earlier chapters
  docker compose -p corvane-mail -f compose.ch27.yaml up -d
  ../scripts/ch27/reset.sh > /dev/null 2>&1
}

stage ch27 ch27 setup && chk ch27 300 ../scripts/ch27/check.sh
finish
