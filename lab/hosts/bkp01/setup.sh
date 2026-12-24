#!/bin/bash
# bkp01: the backup server, for Chapter 24's practical lab.
# LAB ONLY: misconfigured on purpose. The model answer is in
# ch24-answers.md; don't read on if you want to find it all yourself.
set -euo pipefail
S=/root/setup
groupadd operators
useradd -m -s /bin/bash -c "Kari Moen, restores for reporting" \
  -G operators kari.moen
usermod -aG operators pt-audit
# rep01's copy job logs in as this account with a key.
useradd -m -s /bin/bash -c "rep01 copy job" -G backup svc-reports
install -d -m 700 -o svc-reports -g svc-reports /home/svc-reports/.ssh

# The backups. svc-reports is in group backup, which owns them all.
install -d -m 2775 -g backup /srv/backups
for h in dc01 file01 db01 rep01; do
  install -d -m 2775 -g backup /srv/backups/$h
done
echo "lab stand-in for a domain controller backup" \
  > /srv/backups/dc01/systemstate-2027-04-12.bak
echo "lab stand-in for a file server backup" \
  > /srv/backups/file01/full-2027-04-11.bak
echo "lab stand-in for a database dump" \
  > /srv/backups/db01/all-2027-04-12.sql.gz
chmod 640 /srv/backups/{dc01,file01,db01}/*
# rep01's /etc, readable by everyone. The hash is a lab password's.
d=$(mktemp -d)
mkdir "$d/etc"
hash=$(openssl passwd -6 -salt labsalt24 'Fjordline-Aug-24')   # lab only
sed "s|@@HASH@@|$hash|" $S/rep01-shadow > "$d/etc/shadow"
echo rep01 > "$d/etc/hostname"
tar -C "$d" -czf /srv/backups/rep01/etc-2027-04-12.tgz etc
chmod 644 /srv/backups/rep01/etc-2027-04-12.tgz
rm -r "$d"
chgrp -R backup /srv/backups

# The nightly run: a root timer. Its script is safe; its settings
# file, which the script reads as shell code, isn't.
install -m 755 $S/backup-run /usr/local/sbin/backup-run
install -d -m 755 /etc/backup
install -m 664 -g operators $S/jobs.conf /etc/backup/jobs.conf
install -m 644 $S/backup-run.service $S/backup-run.timer \
  /etc/systemd/system/
systemctl enable backup-run.timer

# Restores: any tar command, as root.
install -m 440 $S/operators.sudoers /etc/sudoers.d/operators
visudo -c -q
# A SUID copy of cp, "for restores" too.
install -m 4755 /usr/bin/cp /usr/local/bin/rcp-restore

install -m 644 $S/10-bkp01.conf /etc/ssh/sshd_config.d/10-bkp01.conf
install -m 644 $S/90-siem.conf /etc/rsyslog.d/90-siem.conf
install -m 755 $S/nftables.conf /etc/nftables.conf
