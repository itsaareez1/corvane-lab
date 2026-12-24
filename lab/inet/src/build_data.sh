#!/bin/bash
# Regenerate the training internet's data. Run from corvane-lab/lab
# with the lab up; the generators run inside the Kali container,
# which has python3-cryptography, exiftool and git.
#   inet/src/build_data.sh && docker compose up -d --build inet
set -e
export DOCKER_CONTEXT=${DOCKER_CONTEXT:-colima-corvane}
docker exec kali rm -rf /root/inet-build
docker cp inet kali:/root/inet-build
mkdir -p inet/src/cache-src/carriers.corvane.example_8443/backup
docker exec kali curl -sk https://10.10.20.15:8443/backup/ \
    > inet/src/cache-src/carriers.corvane.example_8443/backup/index.html
docker cp inet/src/cache-src kali:/root/inet-build/src/
docker exec -w /root/inet-build/src kali bash -c '
    rm -rf ../data ../zones
    python3 make_records.py
    python3 make_sites.py
    python3 make_repos.py
    python3 make_index.py'
rm -rf inet/data inet/zones
docker cp kali:/root/inet-build/data inet/data
docker cp kali:/root/inet-build/zones inet/zones
docker exec kali rm -rf /root/inet-build
echo "done: inet/data and inet/zones rebuilt"
