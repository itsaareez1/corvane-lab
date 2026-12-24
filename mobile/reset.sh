#!/bin/bash
# Bring the lab to a known state:  reset.sh [1|2|dock]
#   1 morning, 2 after the change, dock for the practical lab
cd "$(dirname "$0")" && source env.sh
V=${1:-1}; APK=out/driver-1.8.0.apk; [ "$V" = 2 ] && APK=out/driver-1.9.0.apk
A=example.corvane.driver
for p in server tap web frida; do ./stop.sh $p; done
if [ "$V" = dock ]; then
  adb logcat -c; adb install -r out/dock-2.2.0.apk > /dev/null &&
    adb shell pm clear example.corvane.dock > /dev/null && echo "Corvane Dock 2.2.0 ready"
  exit; fi
nohup python3 server/server.py "$V" > .phone/server.log 2>&1 &
echo $! > .phone/server.pid
# The phone finds app.corvane.example at its own address, and the cable
# (adb reverse) leads from there to this computer. It needs no internet.
adb shell 'input keyevent KEYCODE_WAKEUP; svc power stayon true
  cmd connectivity airplane-mode enable
  settings put global http_proxy :0
  settings put global auto_time 0
  locksettings clear --old 2580 > /dev/null
  wm dismiss-keyguard
  su 0 setprop persist.sys.timezone Europe/Oslo
  [ "$(date +%F)" = 2027-04-27 ] || su 0 date 042709102027.00 > /dev/null
  H=/data/local/tmp/hosts
  if ! grep -q corvane /system/etc/hosts; then
    echo "127.0.0.1 localhost app.corvane.example" > $H
    su 0 chmod 644 $H
    su 0 chcon u:object_r:system_file:s0 $H
    su 0 nsenter -t 1 -m -- mount -o bind $H /system/etc/hosts
  fi'
adb reverse --remove-all
for p in 8443 8090; do adb reverse tcp:$p tcp:$p > /dev/null; done
adb shell am force-stop example.torch      # it asks its questions at the start
adb shell "pm path example.torch > /dev/null" || adb install out/torch.apk > /dev/null
adb install -r -d -g "$APK" > /dev/null
adb shell "pm clear $A; pm grant $A android.permission.ACCESS_FINE_LOCATION" > /dev/null
adb logcat -c
[ "$V" = 2 ] && adb shell locksettings set-pin 2580 > /dev/null
# After a change of screen lock the phone may miss a key press: once more
./signin.sh D-9001 > /dev/null || { adb shell pm clear $A > /dev/null
  ./signin.sh D-9001; } && echo "phone and server ready, app $(adb shell dumpsys \
  package $A | sed -n 's/.*versionName=//p' | head -1)"
