#!/bin/bash
# Build time: turn Chapter 4's sftp01 image into a plain Corvane server.
# role.sh makes it jump01, file01 or bkp01 when it starts.
# LAB ONLY: every key and password here is published.
set -euo pipefail
S=/root/setup
for u in opsadmin carrier-nordfrakt carrier-velox svc-backup; do
  userdel -r "$u" 2>/dev/null || userdel "$u"
done
groupdel carriers 2>/dev/null || true
rm -rf /srv/manifests /opt/corvane /root/flag.txt \
  /etc/cron.d/archive-manifests /etc/sudoers.d/opsadmin \
  /etc/ssh/sshd_config.d/00-corvane.conf /etc/nftables.conf
chmod u-s /usr/bin/find
passwd -l root >/dev/null
useradd -m -s /bin/bash -c "Marta Lindqvist, IT" -G sudo mlindqvist
systemctl disable nftables 2>/dev/null || true

install -m 755 $S/role.sh /usr/local/sbin/role.sh
install -m 755 $S/filewatch /usr/local/sbin/filewatch
install -m 644 $S/execlog.so /usr/local/lib/execlog.so
echo /usr/local/lib/execlog.so > /etc/ld.so.preload
install -d /root/keys
install -m 600 $S/keys/* /root/keys/
cat > /etc/ssh/sshd_config.d/10-corvane.conf <<'C'
PermitRootLogin no
PasswordAuthentication yes
UseDNS no
PrintLastLog no
C
# Everything goes to the SIEM.
echo 'authpriv.*;cron.*;user.* @10.10.94.10:514;RSYSLOG_SyslogProtocol23Format' \
  > /etc/rsyslog.d/90-siem.conf
cat > /etc/systemd/system/role.service <<'U'
[Unit]
Description=Make this machine the server its name says
Before=ssh.service cron.service
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/sbin/role.sh
[Install]
WantedBy=multi-user.target
U
cat > /etc/systemd/system/filewatch.service <<'U'
[Unit]
Description=Report changed files to the SIEM
[Service]
EnvironmentFile=/etc/filewatch.conf
ExecStart=/usr/local/sbin/filewatch $FOLDERS
Restart=always
U
systemctl enable role
