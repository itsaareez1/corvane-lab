#!/bin/bash
# The chapter's own virtual phone. phone.sh start [window] | stop | reset
cd "$(dirname "$0")" && source env.sh
N=corvane30; A=$([ "$(uname -m)" = x86_64 ] && echo x86_64 || echo arm64-v8a)
case $1 in
start)
  pgrep -f "avd $N -port 5580" > /dev/null && { echo "already running"; exit; }
  [ -d ".phone/avd/$N.avd" ] || echo no | avdmanager -s create avd -n $N \
    -k "system-images;android-35;google_apis;$A" -d pixel_6 > /dev/null
  W=-no-window; [ "$2" = window ] && W=
  nohup emulator -avd $N -port 5580 $W -no-audio -no-boot-anim \
    -no-snapshot -no-metrics -memory 2048 -cores 3 > .phone/log.txt 2>&1 &
  adb wait-for-device
  until [ "$(adb shell getprop sys.boot_completed 2> /dev/null)" = 1 ]
  do sleep 1; done
  echo "phone ready: Android $(adb shell getprop ro.build.version.release)";;
stop)
  adb emu kill > /dev/null
  while pgrep -f "avd $N -port 5580" > /dev/null; do sleep 0.5; done
  adb kill-server;;
reset) "$0" stop 2> /dev/null; rm -rf ".phone/avd/$N.avd" .phone/avd/$N.ini; "$0" start;;
esac
