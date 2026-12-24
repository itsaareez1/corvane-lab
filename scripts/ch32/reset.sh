#!/bin/bash
# Put Chapter 32's work folder back to the beginning.
# Run it on your own computer, not in the bench.
cd "$(dirname "$0")" || exit
docker exec bench sh -c '
pkill qemu; rm -rf ~/ch32 /tmp/* 2>/dev/null; mkdir ~/ch32 &&
cp -rp /opt/ch32/. ~/ch32/ && cd ~/ch32 &&
rm -rf source reset.sh check.sh' &&
COPYFILE_DISABLE=1 tar --no-xattrs -cf - -C ../../challenges challenge-32 |
  docker exec -i bench tar -xf - -C /home/analyst/ch32 && echo "bench ready"
