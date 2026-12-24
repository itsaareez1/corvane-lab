#!/bin/bash
# Is the lab ready?
cd "$(dirname "$0")" && source env.sh
ok() { if eval "$2" > /dev/null 2>&1; then echo "PASS  $1"; else
  echo "FAIL  $1"; fi; }
ok "the phone answers" 'adb shell getprop sys.boot_completed | grep 1'
ok "it's in airplane mode" 'adb shell settings get global airplane_mode_on | grep 1'
ok "Corvane Driver is installed" 'adb shell pm path example.corvane.driver'
ok "the server answers" './api.sh GET /v1/stops | grep error'
ok "nothing listens to outside" '! lsof -nP -iTCP -sTCP:LISTEN | grep -E "\*:(8443|8090|27042|5038|5580|5581)"'
ok "jadx and Frida are there" 'jadx --version && frida --version'
