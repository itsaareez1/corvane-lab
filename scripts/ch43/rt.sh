#!/bin/bash
# rt.sh FINDING COMMAND...: run one retest step and keep what it
# printed in evidence/retest/FINDING.txt, under the command itself.
# Tokens and keys in the command are left out of the file.
id=${1:?usage: rt.sh FINDING COMMAND...}; shift
mkdir -p evidence/retest
{ echo "\$ $*" | sed 's/Bearer [^ ]*/Bearer .../; s/Key: [^ ]*/Key: .../'
  "$@" 2>&1; rc=$?
  [ $rc = 0 ] || echo "(exit $rc)"
} | tee -a "evidence/retest/$id.txt" | tail -n +2
