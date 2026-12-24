#!/bin/bash
# Print the latest report of a Greenbone task, found by its name.
#   ./last-report.sh "ftp01 full and fast (authenticated)" > ftp01-auth.xml
# Optional second argument: the results filter (default: every result
# with a quality of detection of 70% or more).
# Chapter 12. Uses gmp.sh, so the Greenbone containers must be up.
set -euo pipefail
cd "$(dirname "$0")"
name=${1:?usage: $0 "task name" [filter]}
filter=${2:-rows=-1 min_qod=70}
id=$(./gmp.sh "<get_tasks filter=\"name=&quot;$name&quot;\"/>" \
     | grep -o '<last_report><report id="[^"]*' | head -1 | cut -d'"' -f2)
[ -n "$id" ] || { echo "no finished report for task: $name" >&2; exit 1; }
./gmp.sh "<get_reports report_id=\"$id\" details=\"1\" filter=\"$filter\"/>"
