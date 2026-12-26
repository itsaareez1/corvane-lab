#!/bin/bash
# Chapter 29: the small Kubernetes cluster.
. "$(dirname "$0")/lib.sh"

ch29() {
  docker compose build kali                       # from earlier chapters
  ./kube/fetch.sh
  ./kube/build.sh
  docker compose -f compose.ch29.yaml up -d
  timeout 900 ../scripts/ch29/reset.sh > /dev/null 2>&1
}

lab ch29 600 ../scripts/ch29/check.sh
finish
