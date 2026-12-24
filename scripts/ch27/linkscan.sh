#!/bin/bash
# linkscan.sh skip DOMAIN | all    On the host: tell mx01's link
# scanner to leave one sender's links alone, or to scan all again.
if [ "$1" = skip ]; then
  docker exec mx01 sh -c "echo $2 > /srv/mail/linkscan-skip.txt"
  echo "links from $2 are not scanned"
else
  docker exec mx01 rm -f /srv/mail/linkscan-skip.txt
  echo "all links are scanned"
fi
