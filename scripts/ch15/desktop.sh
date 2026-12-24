#!/usr/bin/env bash
# Start a small virtual desktop in Kali for Burp Suite and ZAP, and
# serve it to the host's browser at http://127.0.0.1:6080/vnc.html
# (with compose.ch15.yaml). Run it inside Kali:  ./desktop.sh
# Stop it with:  ./desktop.sh stop
#
# LAB ONLY. The desktop has no password. compose.ch15.yaml publishes
# it on the host's 127.0.0.1 only, but containers on Kali's lab
# networks can reach port 6080 too. Stop it when you're done.
set -u
export DISPLAY=:1
if [ "${1:-}" = stop ]; then
    pkill -f "websockify .*6080"; pkill x11vnc; pkill fluxbox; pkill Xvfb
    echo "desktop stopped"; exit 0
fi
pgrep Xvfb >/dev/null || { Xvfb :1 -screen 0 1600x1000x24 -nolisten tcp \
    >/tmp/xvfb.log 2>&1 & sleep 1; }
# Open the main windows maximized, as on a small laptop screen.
mkdir -p ~/.fluxbox
cat > ~/.fluxbox/apps <<'EOF'
[app] (class=firefox-esr)
  [Maximized] {yes}
[end]
[app] (title=Burp Suite .* - Temporary Project)
  [Maximized] {yes}
[end]
[app] (title=.*ZAP .*)
  [Maximized] {yes}
[end]
EOF
pgrep fluxbox >/dev/null || { fluxbox >/tmp/fluxbox.log 2>&1 & }
pgrep x11vnc >/dev/null || x11vnc -display :1 -localhost -shared -noxdamage \
    -forever -nopw -quiet -bg -o /tmp/x11vnc.log >/dev/null 2>&1
ss -ltn | grep -q ":6080 " || websockify -D --web /usr/share/novnc \
    6080 localhost:5900 >/tmp/websockify.log 2>&1
sleep 1
echo "desktop ready: open http://127.0.0.1:6080/vnc.html on the host"
