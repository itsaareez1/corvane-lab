#!/bin/bash
# Take Chapter 4's weaknesses and accounts out of the sftp01 image, and
# add what every internal server at Corvane has. Runs at build time.
set -euo pipefail
for u in opsadmin carrier-nordfrakt carrier-velox svc-backup; do
  userdel -r "$u" 2>/dev/null || userdel "$u"
done
groupdel carriers 2>/dev/null || true
rm -rf /srv/manifests /opt/corvane /root/flag.txt \
  /etc/cron.d/archive-manifests /etc/sudoers.d/opsadmin \
  /etc/ssh/sshd_config.d/00-corvane.conf
chmod u-s /usr/bin/find
passwd -l root >/dev/null

# Marta, who runs the servers. No password in the lab: use docker exec.
useradd -m -s /bin/bash -c "Marta Lindqvist, IT" -G sudo mlindqvist
chmod 700 /home/mlindqvist
# Your test account.
useradd -m -s /bin/bash -c "Penetration test, until 2027-04-30" pt-audit
chage -E 2027-04-30 pt-audit

# The internal networks are reached through fw-core01.
cat > /etc/systemd/system/corvane-route.service <<'S'
[Unit]
Description=Route to Corvane's internal networks
After=network.target

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/sbin/ip route replace 10.10.0.0/16 via 10.10.40.254

[Install]
WantedBy=multi-user.target
S
systemctl enable corvane-route nftables
