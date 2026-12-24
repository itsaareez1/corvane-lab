#!/bin/bash
# Press the first button with this text in Corvane Driver:
#   press.sh DELIVERED
cd "$(dirname "$0")" && source env.sh
# Bring the app to the front, the way its icon does
adb shell am start -W -a android.intent.action.MAIN \
  -c android.intent.category.LAUNCHER -f 0x10200000 \
  -n example.corvane.driver/.LoginActivity > /dev/null 2>&1
B=$(adb exec-out uiautomator dump /dev/tty 2> /dev/null | tr '>' '\n' |
  grep -i "text=\"$1\"" | head -1 | grep -o 'bounds="[^"]*"' | tr -cs 0-9 ' ')
set -- $B; [ $# = 4 ] || { echo "no such button"; exit 1; }
adb shell input tap $((($1 + $3) / 2)) $((($2 + $4) / 2))
