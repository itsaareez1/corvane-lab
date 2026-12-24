#!/bin/bash
# sweep.sh: copy the folders where people and jobs leave things from
# each server into sweep/SERVER, so that YARA can read them here.
# In production YARA runs on the servers themselves, through an agent.
for s in jump01 file01 bkp01; do
  rm -rf "sweep/$s"; mkdir -p "sweep/$s"
  ./marta "$s" "sudo tar -cf - --exclude=backups --exclude=dispatch \
    /home /root /opt /srv /tmp 2> /dev/null" | tar -xf - -C "sweep/$s"
  echo "$s: $(find "sweep/$s" -type f | wc -l) files"
done
