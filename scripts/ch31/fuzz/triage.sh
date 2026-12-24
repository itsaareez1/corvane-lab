#!/bin/bash
# Run every crash again and count them by kind and place.
#   ./triage.sh NAME          the NAME of the source, without .c
cd "$(dirname "$0")" || exit
export ASAN_SYMBOLIZER_PATH=/usr/bin/addr2line
for c in out-"$1"/default/crashes/id*; do
  "./target-$1" "$c" 2>&1 | awk '
    /runtime error:/ { sub(/.*\//, ""); sub(/:[0-9]+: runtime error/, "")
                       print; exit }
    /ERROR: Address/ { kind = $3 }
    /^(READ|WRITE)/  { way = $1 }
    /^ *#[0-9]+ .*(tagread|step2)\.c/ {
      sub(/.*\//, "", $NF); print $NF ": " kind ", " way ", in " $4; exit }'
done | sort | uniq -c
