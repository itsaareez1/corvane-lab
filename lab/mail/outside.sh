#!/bin/bash
# One container plays every other sender. Each has its own address.
for a in 33 49 66 90 96 98; do
  ip addr add 10.10.90.$a/24 dev eth0 2>/dev/null
done
mkdir -p /root/ch27 && cp -r /mail/keys /root/ch27/
exec sleep infinity
