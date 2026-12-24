#!/usr/bin/env bash
# Chapter 9: run OWASP Threat Dragon 2.6 on this computer only.
# Usage: ./threat-dragon.sh start | stop
# Open http://127.0.0.1:8090 and choose "Login to Local Session".
# Save writes the model to a JSON file on your computer, named
# after its title. Nothing is kept in the container.
set -eu
# Threat Dragon 2.6.2, pinned by digest (amd64 only; runs under
# emulation on Apple silicon).
IMAGE=owasp/threat-dragon@sha256:\
ec26312b472ad364d5b79283d795f946b9aff9639b798e9f76bfdd243810af17
case "${1:-start}" in
start)
  # Fresh random signing keys each start: no login data is kept.
  key() { openssl rand -hex 32; }
  docker run -d --rm --name threat-dragon --platform linux/amd64 \
    -p 127.0.0.1:8090:3000 \
    -e NODE_ENV=production -e SERVER_API_PROTOCOL=http \
    -e ENCRYPTION_KEYS="[{\"isPrimary\":true,\"id\":0,\
\"value\":\"$(key)\"}]" \
    -e ENCRYPTION_JWT_SIGNING_KEY="$(key)" \
    -e ENCRYPTION_JWT_REFRESH_SIGNING_KEY="$(key)" \
    "$IMAGE" >/dev/null
  echo "Threat Dragon starting on http://127.0.0.1:8090" ;;
stop)
  # rm -f stops and removes in one step, so start works at once.
  docker rm -f threat-dragon >/dev/null 2>&1; echo stopped ;;
esac
