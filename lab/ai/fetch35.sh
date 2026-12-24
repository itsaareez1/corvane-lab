#!/bin/bash
# Chapter 35: fetch the two models once, about 2.3 GB, into the Docker
# volume corvane_models, and check them against the sums below.
# Safe to run again: what's already there isn't fetched twice.
set -e
cat <<'EOF' | docker run --rm -i --user root -v corvane_models:/m \
  --entrypoint bash corvane-kali:latest
cd /m
get() {                       # file, sum, address
  echo "$2  $1" | sha256sum -c --status 2>/dev/null && echo "have $1" && return
  curl -fsSL --retry 5 -C - -o "$1.part" "$3" && mv "$1.part" "$1"
  echo "$2  $1" | sha256sum -c
}
H=https://huggingface.co
get granite-4.2-3b-Q4_K_M.gguf \
  e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5 \
  $H/ibm-granite/granite-4.2-3b-GGUF/resolve/c40945d71cd90f249a56985e8155551a9188dc30/granite-4.2-3b-Q4_K_M.gguf &
get all-MiniLM-L6-v2-Q8_0.gguf \
  263215c3cadd6e16740741a7624ab4cbb6c8e777688bd5331ecfbf5681c2f8ed \
  $H/second-state/All-MiniLM-L6-v2-Embedding-GGUF/resolve/544f204f2eaa2d71361ffc74d6df7170285b286a/all-MiniLM-L6-v2-Q8_0.gguf &
wait
EOF
