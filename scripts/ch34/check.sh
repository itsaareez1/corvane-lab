#!/bin/bash
# Is everything ready for Chapter 34? Run it on your own computer.
cd "$(dirname "$0")" || exit
t() { if eval "$2" > /dev/null 2>&1; then echo "PASS  $1"
      else echo "FAIL  $1"; fi; }
b="docker exec -w /home/analyst/ch34 bench"
k="docker exec -w /root/ch34 kali-rig"
t "the bench has no network"        "! $b python3 -c 'import socket
socket.create_connection((\"10.20.61.40\", 502), 1)'"
t "binwalk is there"                "$b sh -c 'command -v binwalk'"
t "the firmware is complete"        "$b sh -c 'md5sum beltlink-2.3.1.bin |
  grep 461718e07af542790665b8c0cbaca96b'"
t "the rig has no way out"          "! $k ping -c 1 -W 1 192.0.2.1"
t "the controller answers"          "$k ./mb.py 10.20.61.40 values 0 5"
t "the box publishes its figures"   "$k timeout 5 mosquitto_sub \
  -h 10.20.61.41 -t '#' -C 1"
t "the filter answers"              "$k ./mb.py 10.20.61.42 values 0 1"
t "the belt runs"                   "./rig.sh look | grep runs"
