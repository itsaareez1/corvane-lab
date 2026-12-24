#!/bin/bash
# Start a program under QEMU, stopped before its first instruction, and
# connect a debugger.   ./debug.sh PROGRAM [ARGUMENT]
ulimit -c 0
env -i qemu-x86_64 -g 1234 "$@" > /tmp/debug.out 2>&1 &
sleep 0.4
gdb-multiarch -q "$1" -ex "set pagination off" -ex "set confirm off" \
  -ex "set can-use-hw-watchpoints 0" -ex "set width 72" \
  -ex "set disassembly-flavor intel" \
  -ex "target remote 127.0.0.1:1234" 2>&1
kill %1 2> /dev/null
cat /tmp/debug.out
