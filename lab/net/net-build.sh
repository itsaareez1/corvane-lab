#!/bin/bash
# Build-time setup for the internal hosts. LAB ONLY.
set -euxo pipefail
# The DMZ image carries sftp02's accounts and SSH banner. No internal
# host is a carrier transfer server, so they go.
for u in opsadmin svc-transfer carrier-nordfrakt carrier-velox \
         carrier-kestrel; do
  smbpasswd -x "$u" >/dev/null 2>&1 || true
  userdel "$u"
done
rm -f /etc/ssh/sshd_config.d/lab.conf
install -m 755 /srv/net/sw-core01/sw-shell /usr/local/bin/sw-shell
echo build done
