#!/bin/bash
# Chapter 24: Marta's fixes on rep01 (CHG-0453). Run on the host. To
# undo it, recreate rep01 and run hosts-setup.sh again.
set -euo pipefail
cd "$(dirname "$0")"
new=$(openssl rand -hex 16)               # never printed
docker cp -q reportd-lab.conf rep01:/tmp/hardening.conf
docker exec -i rep01 env NEW="$new" bash -s <<'R'
set -euo pipefail
# F83: the logs are readable without sudo; keep only the restart rule
cat > /etc/sudoers.d/reporting <<'S'
# Exception EX-24-01: analysts restart reportd. Owner Marta, until 2027-07
%reporting ALL=(root) NOPASSWD: /usr/bin/systemctl restart reportd.service
S
visudo -c -q
# F84: the archive job runs as svc-reports, and hands tar no file names
chown svc-reports /var/backups/exports
rm -f /var/backups/exports/exports.tgz
cat > /etc/cron.d/exports-archive <<'S'
# Keep a copy of the exports
*/5 * * * * svc-reports tar -C /srv/exports -czf /var/backups/exports/exports.tgz .
S
# F85: only root changes the program, and it no longer runs as root
chown -R root:root /opt/reports/bin && chmod 755 /opt/reports/bin
mkdir -p /etc/systemd/system/reportd.service.d
install -m 644 /tmp/hardening.conf \
  /etc/systemd/system/reportd.service.d/hardening.conf
rm /tmp/hardening.conf
# F86: nothing uses this copy of tar
rm -f /usr/local/bin/rtar
# F87: a new password, in a file only root can read (systemd reads it)
sed -i "s/^DB_PASSWORD=.*/DB_PASSWORD=$NEW/" /etc/reports/reportd.env
chmod 600 /etc/reports/reportd.env
# F88: a new key, readable only by the account that uses it
rm -f /opt/reports/.ssh/id_ed25519*
ssh-keygen -q -t ed25519 -N "" -C svc-reports@rep01 \
  -f /opt/reports/.ssh/id_ed25519
chown -R svc-reports:svc-reports /opt/reports/.ssh
chmod 700 /opt/reports/.ssh
# F89: the contractor's account: locked, expired, out of every group
usermod -L -e 1 -G "" ostrand
rm -f /home/ostrand/.bash_history && chmod 700 /home/ostrand
# F90: the build standard's SSH and logging settings
cat > /etc/ssh/sshd_config.d/10-rep01.conf <<'S'
PasswordAuthentication no
PermitRootLogin no
X11Forwarding no
S
echo 'auth,authpriv.*   @10.10.50.10:514' > /etc/rsyslog.d/90-siem.conf
systemctl daemon-reload
systemctl restart reportd ssh rsyslog
R
docker exec -i db01 sh -c 'mariadb -uroot -p"$MARIADB_ROOT_PASSWORD"' <<S
CREATE OR REPLACE USER reports@'10.10.40.60' IDENTIFIED BY '$new';
GRANT SELECT ON portal_copy.* TO reports@'10.10.40.60';
DROP USER IF EXISTS reports@'%';
S
docker exec rep01 cat /opt/reports/.ssh/id_ed25519.pub |
  docker exec -i bkp01 sh -c 'cat > /home/svc-reports/.ssh/authorized_keys'
echo "rep01: fixes applied"
