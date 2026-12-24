#!/bin/bash
# Put Chapter 34's work folders and the rig back to the beginning.
# Run it on your own computer.
cd "$(dirname "$0")" || exit
for c in bench kali-rig; do
  docker exec $c sh -c 'chmod -R u+w ~/ch34 2>/dev/null; rm -rf ~/ch34
    mkdir ~/ch34 && cp -r /opt/ch34/. ~/ch34/ &&
    cd ~/ch34 && rm -f reset.sh check.sh rig.sh'
  COPYFILE_DISABLE=1 tar --no-xattrs -cf - -C ../../challenges \
    challenge-34 | docker exec -i $c sh -c 'tar -xf - -C ~/ch34'
  echo "$c ready"
done
./rig.sh reset
