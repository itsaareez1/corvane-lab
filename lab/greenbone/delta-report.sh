#!/bin/bash
# Print Greenbone's delta report for a task: its latest finished report
# compared with the one before. Chapter 13 (retesting).
#   ./delta-report.sh "DMZ five hosts, full and fast (unauthenticated)" \
#     | ./gvm_findings.py --delta
# Optional second argument: the results filter (default: every result
# with a quality of detection of 70% or more, in all four delta states:
# gone, new, same and changed).
set -euo pipefail
cd "$(dirname "$0")"
name=${1:?usage: $0 "task name" [filter]}
filter=${2:-rows=-1 min_qod=70 delta_states=gnsc}
ids=$(./gmp.sh '<get_reports details="0" filter="rows=-1"/>' \
  | python3 -c '
import sys, xml.etree.ElementTree as ET
done = [(r.findtext("report/scan_start"), r.get("id"))
        for r in ET.fromstring(sys.stdin.read()).findall("report")
        if r.findtext("task/name") == sys.argv[1]
        and r.findtext("report/scan_run_status") == "Done"]
print(" ".join(i for _, i in sorted(done)[-2:]))' "$name")
read -r old new <<< "$ids"
[ -n "${new:-}" ] || { echo "need two finished reports: $name" >&2; exit 1; }
./gmp.sh "<get_reports report_id=\"$new\" delta_report_id=\"$old\"
  details=\"1\" filter=\"$filter\"/>"
