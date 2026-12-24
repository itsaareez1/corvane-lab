#!/bin/bash
# Load change CHG-0463 into the cluster: rights, doors, network, node.
export DOCKER_CONTEXT=${DOCKER_CONTEXT-}
[ -n "$DOCKER_CONTEXT" ] || unset DOCKER_CONTEXT
docker exec kube01 bash /kube/change.sh
docker restart -t 1 kube01 > /dev/null      # encryption and audit log
docker exec kube01 bash /kube/encrypt.sh && echo "CHG-0463 is in place"
