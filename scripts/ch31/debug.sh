#!/bin/bash
# Start tagread under QEMU, stopped before its first instruction, and
# connect a debugger.   ./debug.sh [-p] SCAN      (-p: with pwndbg)
cd "$(dirname "$0")" || exit
G=gdb-multiarch
[ "$1" = -p ] && { shift; G=/opt/tools/pwndbg/bin/pwndbg; }
ulimit -c 0
env -i qemu-x86_64 -g 1234 bin/tagread "$1" 2> /dev/null &
sleep 0.3
$G -q bin/tagread -ex "set pagination off" -ex "set confirm off" \
  -ex "set can-use-hw-watchpoints 0" \
  -ex "set width 72" -ex "set print elements 48" \
  -ex "set disassembly-flavor intel" -ex "target remote 127.0.0.1:1234"
kill %1 2>/dev/null
