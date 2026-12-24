#!/bin/bash
# Stop one of the lab's helpers:  stop.sh server|tap|web|frida
cd "$(dirname "$0")" && source env.sh
[ -f .phone/$1.pid ] && kill "$(cat .phone/$1.pid)" 2> /dev/null
rm -f .phone/$1.pid
[ "$1" = frida ] && adb shell su 0 pkill frida-server; true
