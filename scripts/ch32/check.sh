#!/bin/bash
# Is Chapter 32's lab complete? Run it on your own computer.
ok() { if docker exec -w /home/analyst/ch32 bench sh -c "$2" \
         > /dev/null 2>&1
       then echo "PASS  $1"; else echo "FAIL  $1"; F=1; fi; }
ok "the bench is running" true
ok "it has no network" '! grep -v -e lo: -e "|" /proc/net/dev'
ok "the box answers" 'echo "W 5000" | ./box | grep -qx GO'
ok "the debugger connects" 'echo kill | ./debug.sh sdcard/main | grep -q 1234'
ok "Ghidra is there" 'test -x /opt/re/ghidra/support/analyzeHeadless'
ok "Java is there" '/opt/re/java/bin/java -version'
ok "Ghidra can decompile" './gh open sdcard/main && ./gh c sdcard/main entry |
  grep -q libc_start_main && rm -rf project'
ok "the practical lab is there" 'test -x found/nattevakt'
exit ${F:-0}
