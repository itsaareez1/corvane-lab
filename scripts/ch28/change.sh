#!/bin/bash
# Load change CHG-0462 into the made-up account.
export DOCKER_CONTEXT=${DOCKER_CONTEXT-}
[ -n "$DOCKER_CONTEXT" ] || unset DOCKER_CONTEXT
docker exec aws-lab /opt/moto/bin/python /cloud/fix.py
