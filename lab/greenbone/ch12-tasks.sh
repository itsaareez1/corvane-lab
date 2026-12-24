#!/bin/bash
# Create Chapter 12's Greenbone scans: the SSH credential for svc-scan,
# three targets and three tasks. It doesn't start them.
#   ./ch12-tasks.sh path/to/svc-scan_ed25519
# Anything that already exists (same name) is left alone, so it's safe
# to run twice. PREFIX="test " ./ch12-tasks.sh ... makes a separate set.
set -euo pipefail
cd "$(dirname "$0")"
key=${1:?usage: $0 path/to/svc-scan_ed25519}
p=${PREFIX:-}
CONFIG=daba56c8-73ec-11df-a475-002264764cea    # Full and fast
SCANNER=08b69003-5fc2-4037-a479-93b440211c73   # OpenVAS Default
IANA_TCP=33d0cd82-57c6-11e1-8ed1-406186ea4fc5  # All IANA assigned TCP
ALL_TCP_UDP100=730ef368-57e2-11e1-a90f-406186ea4fc5
                              # All TCP and Nmap top 100 UDP

id_of() {  # id_of credential|target|task "name"
  ./gmp.sh "<get_${1}s filter=\"name=&quot;$2&quot;\"/>" \
    | grep -o "<$1 id=\"[^\"]*" | head -1 | cut -d'"' -f2 || true
}
new() {    # new credential|target|task "name" "<xml body>"
  local id; id=$(id_of "$1" "$2")
  if [ -n "$id" ]; then echo "exists:  $1 $2" >&2; echo "$id"; return; fi
  id=$(./gmp.sh "<create_$1><name>$2</name>$3</create_$1>" \
       | grep -o ' id="[^"]*' | cut -d'"' -f2)
  [ -n "$id" ] || { echo "failed:  $1 $2" >&2; exit 1; }
  echo "created: $1 $2" >&2; echo "$id"
}

cred=$(new credential "${p}svc-scan on ftp01 (SSH key, IT-2291)" \
  "<type>usk</type><login>svc-scan</login>
   <key><private>$(cat "$key")</private></key>")

t_unauth=$(new target "${p}ftp01 unauthenticated" \
  "<hosts>10.10.20.21</hosts><port_list id=\"$IANA_TCP\"/>")
t_auth=$(new target "${p}ftp01 authenticated" \
  "<hosts>10.10.20.21</hosts><port_list id=\"$IANA_TCP\"/>
   <ssh_credential id=\"$cred\"><port>22</port></ssh_credential>")
t_dmz5=$(new target "${p}CORV-2027-01 DMZ five hosts (TCP + top 100 UDP)" \
  "<hosts>10.10.20.5,10.10.20.21,10.10.20.23,10.10.20.40,10.10.20.53</hosts>
   <port_list id=\"$ALL_TCP_UDP100\"/>")

task() {   # task "name" target-id
  new task "$1" "<config id=\"$CONFIG\"/><target id=\"$2\"/>
                 <scanner id=\"$SCANNER\"/>" > /dev/null
}
task "${p}ftp01 full and fast (unauthenticated)" "$t_unauth"
task "${p}ftp01 full and fast (authenticated)" "$t_auth"
task "${p}DMZ five hosts, full and fast (unauthenticated)" "$t_dmz5"
