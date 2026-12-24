#!/bin/bash
# Chapter 24: Marta runs Lynis on rep01 with Chapter 13's script, then
# takes it off the server again. The report lands in ./lynis/.
set -e
cd "$(dirname "$0")"
../ch13/lynis-on.sh rep01
docker exec rep01 rm -rf /opt/lynis /tmp/lynis-report.dat /tmp/lynis.log
