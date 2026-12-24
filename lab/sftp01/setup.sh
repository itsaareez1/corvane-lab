#!/bin/bash
# Builds sftp01's deliberately weak starting state.
# Every weakness here is listed in the instructor notes for Ch. 4.
set -euo pipefail

# Accounts (lab-only passwords, printed in the book; never reuse)
groupadd carriers
useradd -m -s /bin/bash -G sudo opsadmin
echo 'opsadmin:Corvane-Ops-2026' | chpasswd
useradd -m -s /bin/bash -G carriers carrier-nordfrakt
echo 'carrier-nordfrakt:Nordfrakt2026!' | chpasswd
useradd -m -s /bin/bash -G carriers carrier-velox
echo 'carrier-velox:Velox2026!' | chpasswd
useradd -m -s /bin/bash svc-backup
echo 'svc-backup:backup' | chpasswd
echo 'root:corvane-root' | chpasswd

# Shared drop folder for manifests
install -d -m 2775 -o root -g carriers /srv/manifests/incoming
install -d -m 0777 /srv/manifests/archive

# Too much sudo: opsadmin gets everything with no password
echo 'opsadmin ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/opsadmin
chmod 0440 /etc/sudoers.d/opsadmin

# A root cron job that runs a script anyone can edit
install -d /opt/corvane
cat > /opt/corvane/archive-manifests.sh <<'S'
#!/bin/bash
# Move manifests older than a day to the archive.
find /srv/manifests/incoming -type f -mtime +1 \
  -exec mv {} /srv/manifests/archive/ \;
S
chmod 0777 /opt/corvane/archive-manifests.sh
echo '*/5 * * * * root /opt/corvane/archive-manifests.sh' \
  > /etc/cron.d/archive-manifests

# An old "quick fix": SUID on find, left over from a backup script
chmod u+s /usr/bin/find

# SSH: root login and passwords allowed
cat > /etc/ssh/sshd_config.d/00-corvane.conf <<'S'
# Set up in a hurry during the 2024 carrier onboarding.
PermitRootLogin yes
PasswordAuthentication yes
S

# Range Challenge 4 flag, readable by root only. Encoded so that
# skimming this file doesn't spoil the challenge.
echo 'Q09SVkFORXtzdWlkX2ZpbmRfcnVuc19hc19yb290fQo=' | base64 -d > /root/flag.txt
chmod 600 /root/flag.txt

# Let sshd and rsyslog start under systemd in a container.
# tmp.mount needs mount rights the container doesn't have, so /tmp
# stays a normal directory (mode 1777). A server boots to the
# multi-user target, not a desktop.
systemctl enable ssh cron rsyslog
systemctl mask tmp.mount
systemctl set-default multi-user.target
