#!/bin/sh
# tidewell01: the supplier's own machine.
while sleep 40; do
  [ -e /tmp/off ] || ssh -i /run/copy.key -o StrictHostKeyChecking=accept-new \
    -o LogLevel=ERROR tidewell@jump01 df -h /var > /dev/null 2>&1
done
