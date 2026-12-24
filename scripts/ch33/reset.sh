#!/bin/bash
# Put Chapter 33's work folder back to the beginning.
# Run it on your own computer, not in the bench.
cd "$(dirname "$0")" || exit
docker exec bench sh -c '
pkill qemu; rm -rf ~/ch33 /tmp/* 2>/dev/null; mkdir ~/ch33 &&
cp -rp /opt/ch33/. ~/ch33/ && cd ~/ch33 && rm -f reset.sh check.sh' &&
COPYFILE_DISABLE=1 tar --no-xattrs -cf - -C ../../challenges challenge-33 |
  docker exec -i bench tar -xf - -C /home/analyst/ch33 && echo "bench ready"
