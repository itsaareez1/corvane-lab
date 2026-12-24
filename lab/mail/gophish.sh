#!/bin/bash
# GoPhish, with a password that is published in this file: lab only.
mkdir -p /root/ch27
export GOPHISH_INITIAL_ADMIN_PASSWORD=corvane-lab-only
export GOPHISH_INITIAL_ADMIN_API_TOKEN=$(printf corvane-lab | \
  sha256sum | cut -c1-64)
echo "$GOPHISH_INITIAL_ADMIN_API_TOKEN" > /root/ch27/.apikey
cd /usr/lib/gophish
sed 's/127.0.0.1:3333/0.0.0.0:3333/
     s/"trusted_origins": \[\]/"trusted_origins": ["127.0.0.1:3333"]/' \
  /etc/gophish/config.json > /tmp/gophish.json
exec ./gophish --config /tmp/gophish.json
