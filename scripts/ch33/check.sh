#!/bin/bash
# Is Chapter 33's lab complete? Run it on your own computer.
ok() { if docker exec -w /home/analyst/ch33 bench bash -c "$2" \
         > /dev/null 2>&1
       then echo "PASS  $1"; else echo "FAIL  $1"; F=1; fi; }
ok "the bench is running" true
ok "it has no network" '! grep -v -e lo: -e "|" /proc/net/dev'
ok "a logo is shown" './run bin/2019/logo samples/nordlast.logo | grep van'
ok "ARM64 programs run" './run bin/arm64/lanes < /dev/null'
ok "the debugger connects" 'echo kill | ./debug.sh bin/2019/lanes | grep 0x'
ok "clang is there" 'clang --version'
ok "Rust is there" 'rustc --version'
ok "the practical lab is there" 'test -x lab/tally && test -x lab/locker'
exit ${F:-0}
