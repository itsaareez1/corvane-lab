#!/bin/bash
# probe.sh: what a carrier sees. Try to read sftp01's SSH banner
# N times, one second apart, and count what came back.
# Usage: probe.sh [N] [SOURCE-ADDRESS]
n=${1:-20}; src=${2:-}; ok=0; refused=0; none=0
for i in $(seq "$n"); do
  reply=$(timeout 3 nc -w 2 ${src:+-s "$src"} 10.10.20.22 22 \
            </dev/null 2>/dev/null | head -1)
  case $reply in
    SSH-*)          ok=$((ok + 1)) ;;
    "Not allowed"*) refused=$((refused + 1)) ;;
    *)              none=$((none + 1)) ;;
  esac
  sleep 1
done
echo "$(date -u +%H:%M:%S) from ${src:-default}: $ok banner," \
  "$refused refused, $none no answer"
