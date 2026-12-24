#!/bin/sh
# gk-look 0.3: what is this machine? It only reads.
# Made for the lab of this book. It isn't a real intruder's tool.
echo "== gk-look =="
id
hostname
uname -sr
getent passwd | cut -d: -f1,6
df -h / | tail -1
ls /srv /opt 2> /dev/null
