#!/bin/sh
# Registers the runner with git.lab.test the first time (instance-wide,
# so every repository's workflows can use it), then waits for jobs.
# Jobs run straight on this machine as user runner ("host" mode).
set -e
cd /home/runner
until curl -fsS -o /dev/null https://git.lab.test/api/healthz; do sleep 2; done
[ -f .runner ] || gitea-runner register --no-interactive \
  --instance https://git.lab.test --token "$RUNNER_TOKEN" \
  --name "$(hostname)" --labels self-hosted:host,linux:host >/dev/null
exec gitea-runner daemon
