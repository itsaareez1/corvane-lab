#!/usr/bin/env bash
# Chapter 23: the capture Marta takes on fw-core01, of everything that
# crosses it for SECONDS seconds (default 300), sent to kali-corp's
# /root/ch23/fw-core01.pcap. Run it from corvane-lab/lab on the host.
set -eu
s=${1:-300}
docker exec fw-core01 timeout "$s" tcpdump -i any -s 0 -w /tmp/cap.pcap \
  2>&1 | tail -2
docker exec fw-core01 cat /tmp/cap.pcap \
  | docker exec -i kali-corp sh -c 'cat > /root/ch23/fw-core01.pcap'
docker exec fw-core01 rm /tmp/cap.pcap
echo "sent fw-core01.pcap"
