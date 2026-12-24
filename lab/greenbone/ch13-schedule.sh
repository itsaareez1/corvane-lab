#!/bin/bash
# Chapter 13: the weekly DMZ scan for Corvane's own vulnerability
# management programme. Creates a schedule, a target for the whole DMZ
# range with its exclusions, and a task that uses both. It doesn't
# start anything; the schedule does that.
#   ./ch13-schedule.sh
# Anything that already exists (same name) is left alone.
set -euo pipefail
cd "$(dirname "$0")"
CONFIG=daba56c8-73ec-11df-a475-002264764cea    # Full and fast
SCANNER=08b69003-5fc2-4037-a479-93b440211c73   # OpenVAS Default
IANA_TCP=33d0cd82-57c6-11e1-8ed1-406186ea4fc5  # All IANA assigned TCP

id_of() {  # id_of schedule|target|task "name"
  ./gmp.sh "<get_${1}s filter=\"name=&quot;$2&quot;\"/>" \
    | grep -o "<$1 id=\"[^\"]*" | head -1 | cut -d'"' -f2 || true
}
new() {    # new schedule|target|task "name" "<xml body>"
  local id; id=$(id_of "$1" "$2")
  if [ -n "$id" ]; then echo "exists:  $1 $2" >&2; echo "$id"; return; fi
  id=$(./gmp.sh "<create_$1><name>$2</name>$3</create_$1>" \
       | grep -o ' id="[^"]*' | cut -d'"' -f2)
  [ -n "$id" ] || { echo "failed:  $1 $2" >&2; exit 1; }
  echo "created: $1 $2" >&2; echo "$id"
}

# Every Tuesday at 06:00 UTC (07:00 in Port Halden in winter, 08:00 in
# summer), for at most two hours. First run: Tuesday 2 March 2027.
sched=$(new schedule "Weekly, Tuesday 06:00 UTC, 2 hours" \
"<timezone>UTC</timezone><icalendar>BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Corvane//Vulnerability management//EN
BEGIN:VEVENT
DTSTART:20270302T060000Z
DURATION:PT2H
RRULE:FREQ=WEEKLY;BYDAY=TU
END:VEVENT
END:VCALENDAR</icalendar>")

# The whole range, so a new machine is scanned the week it appears.
# ARP and TCP probes as well as ping: wms-ts01 ignores ping.
target=$(new target "Corvane DMZ 10.10.20.0/24 (weekly)" \
  "<hosts>10.10.20.0/24</hosts>
   <exclude_hosts>10.10.20.1,10.10.20.31,10.10.20.32,10.10.20.60,
     10.10.20.97,10.10.20.98,10.10.20.99,10.10.20.250</exclude_hosts>
   <alive_tests>ICMP, TCP-ACK Service &amp; ARP Ping</alive_tests>
   <port_list id=\"$IANA_TCP\"/>")

new task "Corvane weekly DMZ scan" \
  "<config id=\"$CONFIG\"/><target id=\"$target\"/>
   <scanner id=\"$SCANNER\"/><schedule id=\"$sched\"/>
   <preferences><preference>
     <scanner_name>max_hosts</scanner_name><value>5</value>
   </preference></preferences>" > /dev/null
