#!/bin/sh
# Generate host keys on first start, then run sshd and Apache.
ssh-keygen -A >/dev/null
/usr/sbin/sshd
exec httpd-foreground
