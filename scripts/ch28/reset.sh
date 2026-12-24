#!/bin/bash
# Put the made-up AWS account back as it was, and copy the scripts in.
export DOCKER_CONTEXT=${DOCKER_CONTEXT-}
[ -n "$DOCKER_CONTEXT" ] || unset DOCKER_CONTEXT
cd "$(dirname "$0")" || exit
docker restart -t 1 aws-lab > /dev/null
docker exec audit01 mkdir -p /root/ch28
docker cp -q . audit01:/root/ch28/
docker exec audit01 sh -c 'rm -rf /root/.aws/cli/cache
  cd /root/ch28 && rm -f before.* after.* test.*'
t=$(docker inspect -f '{{.State.StartedAt}}' aws-lab)
for _ in $(seq 60); do
  docker logs --since "$t" aws-lab 2>&1 | grep -q ready && break
  sleep 1
done
docker logs --since "$t" aws-lab 2>&1 | grep ready
