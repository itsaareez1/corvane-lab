#!/bin/bash
# A pre-commit hook: refuses a commit that pfcheck or gitleaks
# objects to. Install: cp ../precommit.sh .git/hooks/pre-commit
top=$(git rev-parse --show-toplevel)
"$top/../pfcheck.py" "$top" || { echo "commit refused"; exit 1; }
gitleaks git "$top" --pre-commit --staged --redact --no-banner \
  >/dev/null 2>&1 || { echo "gitleaks: a secret is staged"; exit 1; }
