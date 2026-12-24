#!/bin/bash
# Is the exercise network as the chapter expects it?
t() { if eval "$2" > /dev/null 2>&1; then echo "PASS  $1"
      else echo "FAIL  $1"; fi; }
x="docker exec"
t "the exercise network has no way out" \
  "! $x kali-red curl -s -m 3 -o /dev/null http://192.0.2.1 &&
   ! $x kali-red getent hosts example.com"
t "jump01, file01 and bkp01 are up" \
  "for h in jump01 file01 bkp01; do
     $x emu-\$h test -e /etc/role.done || exit 1; done"
t "the warehouse system is running" \
  "$x kali-red python3 /root/ch36/siem.py wms | grep -q RUNNING"
t "the SIEM answers" "$x kali-red curl -sf http://siem01:8000/rules"
t "ATT&CK 20.1 is there" \
  "$x kali-red test -s /opt/intel/enterprise-attack-20.1.json"
t "Atomic Red Team's test files are there" \
  "$x kali-red test -s /opt/atomics/T1087.001/T1087.001.yaml"
