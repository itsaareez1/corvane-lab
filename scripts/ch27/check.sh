#!/bin/bash
# Chapter 27: is the lab ready? Run on the host.
p() { if eval "$2" >/dev/null 2>&1; then echo "PASS $1"
      else echo "FAIL $1"; fi; }
port() { docker exec "$1" python3 -c "import socket
socket.create_connection(('127.0.0.1', $2), 2)"; }
p "maildns answers" "docker exec kali-mail dig +short MX \
   corvane.example | grep -q outlook"
for m in mx01 mx02; do
  p "$m takes mail" "port $m 25"
  p "$m checks mail" "port $m 11332"
  p "$m shows mail" "port $m 8025"
done
p "GoPhish is up" "port kali-mail 3333"
p "outside has its addresses" "docker exec outside ip addr show eth0 | \
   grep -q 10.10.90.90"
p "nothing gets out" "! docker exec kali-mail timeout 3 bash -c \
   'echo > /dev/tcp/1.1.1.1/53'"
