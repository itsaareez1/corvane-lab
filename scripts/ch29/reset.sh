#!/bin/bash
# An empty cluster, filled again. reset.sh [staging]
export DOCKER_CONTEXT=${DOCKER_CONTEXT-}
[ -n "$DOCKER_CONTEXT" ] || unset DOCKER_CONTEXT
cd "$(dirname "$0")" || exit
docker start kube01 kaudit > /dev/null
docker exec kube01 sh -c 'cd /var/lib/rancher && touch wipe && rm -f version'
docker restart -t 1 kube01 > /dev/null
docker exec kaudit rm -rf /root/ch29
docker cp -q . kaudit:/root/ch29
docker cp -q ../../lab/kube/charts kaudit:/root/ch29/charts
docker exec kaudit kubectl version --client > /dev/null 2>&1
docker exec kube01 bash /kube/seed.sh "${1:-corvane}"
