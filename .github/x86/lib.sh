#!/bin/bash
# Helpers for the chapter checks on GitHub's x86 runner. Each group
# script follows the chapters' "Update the Lab" sections, in order, and
# writes one RESULT line per chapter. Long output stays folded away; only
# its last lines are shown, with long strings masked.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/../../lab" || exit 1
LOG=$(mktemp); RESULTS=$(mktemp)

mask() { sed -E 's/[A-Za-z0-9+\/_=-]{32,}/<long>/g'; }
# mask2: for logs of lab services, which may name a secret
mask2() { mask | sed -E \
  's/((pass|psk|secret|token|key|pin)[a-z_]*[ ]*[=:][ ]*)[^ ]+/\1<masked>/Ig'; }
res() { echo "RESULT $1 $2 $3" | tee -a "$RESULTS"; }
note() { echo "NOTE $*"; }

# running NAME...: every named container is running
running() {
  local c
  for c in "$@"; do
    [ "$(docker inspect -f '{{.State.Running}}' "$c" 2>/dev/null)" = true ] ||
      { echo "not running: $c"; return 1; }
  done
}

# verify: the lab's own check has to end with no failure
verify() {
  local out
  out=$(./verify_lab.sh | tail -1)
  note "verify_lab.sh: $out"
  echo "$out" | grep -q 'Failed: 0'
}

# into NAME FOLDER...: copy chapter folders into a container, as the
# chapters do with "docker cp"
into() {
  local c=$1 d; shift
  for d in "$@"; do
    docker exec "$c" mkdir -p "/root/$d"
    docker cp "../scripts/$d/." "$c:/root/$d/"
  done
}

# earlier [net]: build the images that the chapters before this one
# leave behind, in the order the chapters build them. A later image
# starts from an earlier one, so one build of everything at once fails.
earlier() {
  docker compose build
  docker compose --profile ch10 --profile ch11 --profile ch12 build
  [ "${1:-}" != net ] ||
    docker compose -f compose.yaml -f compose.ch23.yaml build
}

# runner22: Chapter 22's runner image, built as that chapter says for
# x86. Later chapters take Trivy's database out of it.
runner22() {
  ( cd ci && ARCH=amd64 ./fetch.sh )
  docker compose -f compose.yaml -f compose.portal.yaml \
    -f compose.ch17.yaml -f compose.ch18.yaml -f compose.ch19.yaml \
    -f compose.ch20.yaml -f compose.ch21.yaml -f compose.ch22.yaml \
    build --build-arg ARCH=amd64 ci-runner01
}

# stage CHAPTER FUNCTION [setup]: run a chapter's commands and stop at
# the first one that fails. With "setup", success writes no RESULT line,
# because a check script follows.
stage() {
  local ch=$1 fn=$2 mode=${3:-} rc
  echo "::group::$ch: lab commands"
  ( set -e; $fn ) > "$LOG" 2>&1; rc=$?
  if [ $rc -eq 0 ]; then
    tail -n 6 "$LOG" | mask; echo "::endgroup::"
    [ "$mode" = setup ] || res "$ch" PASS \
      "lab commands ran; $(grep '^NOTE ' "$LOG" | cut -c6- | mask | paste -sd';' -)"
  else
    tail -n 80 "$LOG" | mask; echo "::endgroup::"
    res "$ch" FAIL "a lab command stopped with an error (see the log)"
  fi
  return $rc
}

# chk CHAPTER SECONDS COMMAND...: run a check script until every line
# says PASS, or until the time is up
chk() {
  local ch=$1 t=$2 out p f; shift 2
  local end=$((SECONDS + t))
  while :; do
    out=$("$@" 2>&1)
    echo "$out" | grep -q '^FAIL' || break
    [ $SECONDS -ge $end ] && break
    sleep 15
  done
  echo "$out" | mask
  p=$(echo "$out" | grep -c '^PASS'); f=$(echo "$out" | grep -c '^FAIL')
  if [ "$f" -eq 0 ] && [ "$p" -gt 0 ]; then
    res "$ch" PASS "check script: $p of $p"
  else
    res "$ch" FAIL "check script: $p passed, $f failed"
    if declare -F "diag_$ch" > /dev/null; then
      echo "::group::$ch: more detail"
      "diag_$ch" 2>&1 | mask2 | tail -n 60
      echo "::endgroup::"
    fi
  fi
}

# lab CHAPTER SECONDS COMMAND...: the chapter's commands, then its check.
# (Not "stage && chk": inside such a list the shell would not stop at a
# failing command.)
lab() {
  local ch=$1 t=$2 rc; shift 2
  stage "$ch" "$ch" setup; rc=$?
  [ $rc -eq 0 ] || return 0
  chk "$ch" "$t" "$@"
}

# first: what has to be there before the group's first chapter
first() {
  stage base "$1" setup; local rc=$?
  [ $rc -eq 0 ] || { finish; exit 1; }
}

finish() {
  echo
  echo "==== $(uname -m), $(. /etc/os-release; echo "$PRETTY_NAME")," \
    "kernel $(uname -r), Docker $(docker version -f '{{.Server.Version}}')," \
    "Compose $(docker compose version --short)"
  cat "$RESULTS"
  { echo '```'; cat "$RESULTS"; echo '```'; } >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
  ! grep -q ' FAIL ' "$RESULTS"
}
