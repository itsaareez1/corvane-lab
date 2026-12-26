#!/bin/bash
# Chapter 15: does Burp's own browser start in Kali on an x86 computer?
# Burp is a program with windows, so this script presses keys and clicks
# on Kali's virtual desktop and keeps a picture after every step. The
# steps come from the workflow's "steps" field, for example
#   sleep:40 key:Return click:800,600 type:hello
# With no steps, Burp is only started and its first window is pictured.
. "$(dirname "$0")/lib.sh"
SH=${GITHUB_WORKSPACE:-/tmp}/shots; mkdir -p "$SH"; N=0
k() { docker exec -e DISPLAY=:1 kali "$@"; }
shot() {
  N=$((N + 1))
  k import -window root /tmp/s.png &&
    docker cp -q kali:/tmp/s.png "$SH/$(printf %02d $N)-$1.png"
  k bash -c 'for w in $(xdotool search --onlyvisible --name . 2>/dev/null)
    do echo "  window: $(xdotool getwindowname $w)," \
      $(xdotool getwindowgeometry $w | tail -n 2); done' | mask
}

ch15b() {
  docker compose up -d --build
  docker compose -f compose.yaml -f compose.ch15.yaml up -d kali
  into kali ch15
  docker exec kali bash -c 'apt-get update -qq &&
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq xdotool \
      imagemagick > /dev/null'
  docker exec -w /root/ch15 kali ./desktop.sh
  docker exec -d -e DISPLAY=:1 kali bash -c \
    'nohup burpsuite > /tmp/burp.log 2>&1'
  dpkg_line=$(docker exec kali dpkg-query -W -f='${Package} ${Version} ${Architecture}' burpsuite)
  echo "$dpkg_line"
}
first ch15b

sleep 45; shot start
for s in ${BURP_STEPS:-}; do
  a=${s%%:*}; v=${s#*:}
  case $a in
    sleep) sleep "$v";;
    key)   k xdotool key "$v";;
    click) k xdotool mousemove ${v/,/ } click 1;;
    type)  k xdotool type --delay 40 "${v//_/ }";;
  esac
  sleep 3; shot "$a"
done

echo "::group::what runs"
k bash -c 'pgrep -fa "chrome|chromium" | cut -c1-240 | head -n 8
  ls -d /root/.BurpSuite/burpbrowser/*/ 2>/dev/null
  tail -n 15 /tmp/burp.log' | mask
echo "::endgroup::"
if k pgrep -f "burpbrowser.*chrome" > /dev/null; then
  res ch15 PASS "Burp's own browser is running"
else
  res ch15 FAIL "Burp's own browser is not running"
fi
finish
