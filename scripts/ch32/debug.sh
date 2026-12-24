#!/bin/bash
# Start a program under QEMU, stopped before its first instruction, and
# connect a debugger.   ./debug.sh [-d DATE] [-t TIME] PROGRAM [INPUT]
D=2027-05-12 T=08:00
while getopts d:t: o; do
  case $o in d) D=$OPTARG ;; t) T=$OPTARG ;; *) exit 2 ;; esac
done
shift $((OPTIND - 1))
P=$(realpath "$1"); I=$(realpath "${2:-/dev/null}")
L=$(realpath "$(dirname "$0")/lab/clock.so")
ulimit -c 0
(cd "$(dirname "$P")" && exec qemu-x86_64 -g 1234 \
  -L /usr/x86_64-linux-gnu -E LD_PRELOAD="$L" \
  -E LAB_TIME="$(date -u -d "$D $T" +%s)" "$P" < "$I" 2> /dev/null) &
sleep 0.4
gdb-multiarch -q "$P" -ex "set pagination off" -ex "set confirm off" \
  -ex "set can-use-hw-watchpoints 0" -ex "set width 72" \
  -ex "set sysroot /usr/x86_64-linux-gnu" \
  -ex "set auto-solib-add off" -ex "set disassembly-flavor intel" \
  -ex "target remote 127.0.0.1:1234" 2>&1
pkill -f "qemu-x86_64 -g 1234" 2> /dev/null
