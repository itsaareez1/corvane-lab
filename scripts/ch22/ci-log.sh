#!/bin/bash
# ci-log.sh REPO BRANCH [JOB]: waits for the workflow run of BRANCH's
# newest commit on git.lab.test to finish, then prints the run's result,
# its jobs, and the log of JOB (without the timestamps and the runner's
# own lines). Uses the token in ~/.netrc. Chapter 22.
#   ./ci-log.sh corvane/shop pentest/ppe-proof test
A=https://git.lab.test/api/v1
r=$1 b=$2 job=${3:-}
sha=$(curl -sn "$A/repos/$r/branches/${b//\//%2F}" | jq -r .commit.id)
for i in $(seq 200); do
  run=$(curl -sn "$A/repos/$r/actions/runs?limit=20" |
    jq --arg s "$sha" '[.workflow_runs[] | select(.head_sha == $s)][0]')
  [ "$(jq -r .status <<< "$run")" = completed ] && break
  sleep 3
done
id=$(jq -r .id <<< "$run")
jq -r '"run \(.run_number) of \(.path | split("@")[0]): \(.display_title)" +
  " (\(.head_sha[0:7])): \(.conclusion)"' <<< "$run"
jobs=$(curl -sn "$A/repos/$r/actions/runs/$id/jobs")
jq -r '.jobs[] | "  job \(.name): \(.conclusion // .status)"' <<< "$jobs"
[ -n "$job" ] || exit 0
jid=$(jq -r --arg j "$job" '.jobs[] | select(.name == $j) | .id' <<< "$jobs")
echo "--- log of $job"
curl -sn "$A/repos/$r/actions/jobs/$jid/logs" | cut -c30- |
  sed -n '/^Complete job name/,$p' | sed '1d' |
  grep -v -E '^(::(end)?group::|shell: |env:$|  [A-Z_]+: |Cleaning up container)'
