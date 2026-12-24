#!/bin/bash
# Is Chapter 31's lab complete? Run it on your own computer.
ok() { if docker exec bench sh -c "$2" > /dev/null 2>&1
       then echo "PASS  $1"; else echo "FAIL  $1"; F=1; fi; }
ok "the bench is running" true
ok "it has no network" '! grep -v -e lo: -e "|" /proc/net/dev'
ok "tagread sorts a parcel" './gate good.scan | grep -q "lane 3"'
ok "the debugger connects" 'echo kill | ./debug.sh good.scan | grep -q _start'
ok "pwndbg is there" 'test -x /opt/tools/pwndbg/bin/pwndbg'
ok "the fuzzer is there" 'afl-fuzz --version | grep -q afl'
ok "the practical lab is built" 'test -x beat/beat && test -x challenge-31/coldlog'
exit ${F:-0}
