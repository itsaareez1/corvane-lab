#!/bin/bash
# Build a program for fuzzing and fuzz it for some seconds.
#   ./fuzz.sh SOURCE SECONDS [plain]
# "plain" keeps the checksum in, to see what that does.
cd "$(dirname "$0")" || exit
export AFL_QUIET=1 AFL_NO_UI=1 AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1 \
  AFL_SKIP_CPUFREQ=1 AFL_NO_AFFINITY=1
N=$(basename "$1" .c)${3:+-$3}
U=${3:+-include plain.h}
rm -rf "out-$N"
afl-clang-fast -g $U -fsanitize=address,undefined \
  -fno-sanitize-recover=all -o "target-$N" "$1" || exit
afl-fuzz -s 2 -V "$2" -i seeds -o "out-$N" -- "./target-$N" @@ \
  > "log-$N" 2>&1
rm -f "out-$N"/default/crashes/README.txt
awk -F' *: ' '/^(run_time|execs_done|corpus_count|saved_crashes)/ {
  printf "%-14s %s\n", $1, $2}' "out-$N/default/fuzzer_stats"
