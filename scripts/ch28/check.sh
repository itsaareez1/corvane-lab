#!/bin/bash
# Chapter 28: is the lab ready? Run on the host.
export DOCKER_CONTEXT=${DOCKER_CONTEXT-}
[ -n "$DOCKER_CONTEXT" ] || unset DOCKER_CONTEXT
p() { if eval "$2" >/dev/null 2>&1; then echo "PASS $1"
      else echo "FAIL $1"; fi; }
a() { docker exec audit01 aws "$@"; }
p "you are yourself" "a sts get-caller-identity --profile pt-tester | \
   grep -q 123456789012"
p "you may audit production" "a iam list-roles --profile audit"
p "you may audit the test account" "a iam list-roles --profile audit-test"
p "you may not change anything" "! a iam create-user --user-name x \
   --profile audit"
p "you may not read secrets" "! a secretsmanager get-secret-value \
   --secret-id portal/prod/db --profile audit"
p "Prowler starts" "docker exec audit01 prowler aws --list-services"
p "nothing gets out" "! docker exec audit01 timeout 3 bash -c \
   'echo > /dev/tcp/1.1.1.1/443'"
