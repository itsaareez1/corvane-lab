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
  # The portal's images, one release on the other, up to Chapter 22's
  # rc6: the cluster's partner API starts from that one.
  local f="-f compose.yaml -f compose.portal.yaml" n
  docker compose $f build portal-app-1
  for n in 17 18 19 20 21; do
    f="$f -f compose.ch$n.yaml"
    docker compose $f build portal-app-1
  done
  docker compose $f -f compose.ch22.yaml -f compose.ch22-rc6.yaml build shop
  docker volume create corvane_ci-runner-data
  docker run --rm -v corvane_ci-runner-data:/home/runner \
    --entrypoint true corvane-ci-runner:6.2.1
}
first base
lab ch29 600 ../scripts/ch29/check.sh
finish
