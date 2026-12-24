#!/bin/bash
# The tester's proxy between app and server:  tap.sh on [ca] | show | off
cd "$(dirname "$0")" && source env.sh
case $1 in
on) ./stop.sh tap
  nohup python3 -u tap.py ${2:+--ca $2} > .phone/tap.log 2>&1 &
  echo $! > .phone/tap.pid
  adb shell settings put global http_proxy 127.0.0.1:8090
  adb reverse --remove tcp:8443 2> /dev/null    # no way around it
  adb shell pm clear example.corvane.driver > /dev/null;;
show) cat .phone/tap.log;;
off) ./stop.sh tap; adb shell settings put global http_proxy :0
  adb reverse tcp:8443 tcp:8443 > /dev/null;;
esac
