#!/bin/bash
# Load a script into the app that's in front on the lab's phone:
#   frida.sh frida/place.js     load it, and wait until it listens
#   frida.sh show               what it has seen
cd "$(dirname "$0")" && source env.sh
F=/data/local/tmp/frida-server; L=.phone/frida.log
[ "$1" = show ] && { grep -v "^$" $L; exit; }
adb shell ls $F > /dev/null 2>&1 || adb push .tools/frida-server $F > /dev/null
adb shell pidof frida-server > /dev/null || {
  adb shell "su 0 sh -c '$F -l 127.0.0.1:27042 > /dev/null 2>&1 &'"; sleep 1; }
adb forward tcp:27042 tcp:27042 > /dev/null
[ -f .phone/frida.pid ] && kill "$(cat .phone/frida.pid)" 2> /dev/null
nohup frida -H 127.0.0.1:27042 -F -l "$1" -q -t inf > $L 2>&1 < /dev/null &
echo $! > .phone/frida.pid
for i in $(seq 60); do grep -q listening $L && exit 0; sleep 0.2; done
cat $L; exit 1
