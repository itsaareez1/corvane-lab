#!/bin/bash
# Types a test driver's number and PIN into the app:  signin.sh D-9001
cd "$(dirname "$0")" && source env.sh
PIN=$(sed -n "s/^PINS.*\"$1\": \"\([0-9]*\)\".*/\1/p" server/server.py)
adb shell "am start -W -n example.corvane.driver/.LoginActivity" > /dev/null
for i in $(seq 12); do       # wait until the screen can be typed on
  W=$(adb shell "dumpsys window | grep mCurrentFocus")
  [[ $W = *StopsActivity* ]] && exit 0        # still signed in
  [[ $W = *LoginActivity* ]] &&
    adb shell "dumpsys input_method" | grep -q "hintText=Driver number" &&
    sleep 0.3 && break
  sleep 0.2; done
adb shell "input text $1; input keyevent 61; input text $PIN
  input keyevent 61; input keyevent 66"
for i in $(seq 16); do
  adb shell dumpsys activity activities | grep -q "ResumedActivity.*StopsActivity" \
    && exit 0; sleep 0.25; done
echo "the app didn't sign in"; exit 1
