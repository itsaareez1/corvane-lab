#!/bin/bash
# Chapter 29: the small Kubernetes cluster.
. "$(dirname "$0")/lib.sh"

ch29() {
  ./kube/fetch.sh
  ./kube/build.sh
  docker compose -f compose.ch29.yaml up -d
  timeout 900 ../scripts/ch29/reset.sh > /dev/null 2>&1
}

# The reader arrives with the volume of Chapter 22's runner, which
# holds Trivy's database. Docker fills a new volume from the image.
base() {
  earlier; runner22
  docker volume create corvane_ci-runner-data
  docker run --rm -v corvane_ci-runner-data:/home/runner \
    --entrypoint true corvane-ci-runner:6.2.1
}
first base
lab ch29 600 ../scripts/ch29/check.sh
finish
