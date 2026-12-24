#!/bin/bash
# Build the chapter's images and put them where the cluster finds them.
set -e
cd "$(dirname "$0")/images"
R=registry.corvane.example
A=$(docker version --format '{{.Server.Arch}}')
for i in partner-api:2.3.2 partner-api:2.3.3 tracking:1.4.0 tracking:1.4.1
do
  docker build -q -t "$R/$i" -f "${i/:/-}.Dockerfile" . > /dev/null
  echo "built $i"
done
docker save --platform "linux/$A" $R/partner-api:2.3.2 \
  $R/partner-api:2.3.3 $R/tracking:1.4.0 $R/tracking:1.4.1 debian:13 |
  docker run --rm -i -v corvane_kube_images:/i debian:13 \
  sh -c 'cat > /i/corvane.tar'
docker save --platform "linux/$A" $R/partner-api:2.3.2 |
  docker run --rm -i -v corvane_kube_images:/i debian:13 \
  sh -c 'mkdir -p /i/scan && cat > /i/scan/partner-api-2.3.2.tar'
docker save --platform "linux/$A" debian:13 |
  docker run --rm -i -v corvane_kube_images:/i debian:13 \
  sh -c 'cat > /i/scan/debian-13.tar'
