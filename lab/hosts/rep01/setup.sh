#!/bin/bash
# rep01: the reporting server. A contractor, Olav Strand, built it in
# August 2024 for CHG-0217, to send big customers their nightly figures
# from db01. LAB ONLY: every weakness here is in Chapter 24.
set -euo pipefail
S=/root/setup
# The analysts who read the reports, and the account that sends them.
groupadd reporting
useradd -m -s /bin/bash -c "Lars Eide, analyst" -G reporting lars.eide
useradd -m -s /bin/bash -c "Kari Moen, analyst" -G reporting kari.moen
usermod -aG reporting pt-audit          # "the same rights as an analyst"
useradd -r -d /opt/reports -s /usr/sbin/nologin svc-reports
# The contractor, whose last day was 29 November 2024.
useradd -m -s /bin/bash -c "Olav Strand, contractor" \
  -G sudo,reporting ostrand
echo 'ostrand:Fjordline-Aug-24' | chpasswd     # lab only
chage -d 2024-08-12 ostrand
chmod 755 /home/ostrand
install -m 644 -o ostrand -g ostrand $S/bash_history \
  /home/ostrand/.bash_history

# The report service: runs as root, from a folder analysts can write to.
install -d -m 755 /opt/reports /etc/reports /var/log/reports
install -d -m 2775 -g reporting /opt/reports/bin
install -m 755 $S/reportd /opt/reports/bin/reportd
install -m 644 $S/reportd.env /etc/reports/reportd.env
install -m 644 $S/reportd.service /etc/systemd/system/reportd.service
install -m 644 $S/nightly.log /var/log/reports/nightly.log
systemctl enable reportd

# The exports: a shared folder, archived by root's cron job.
install -d -m 2775 -g reporting /srv/exports
install -d -m 755 /var/backups/exports
while read -r c n; do
  printf 'date,shipments,on_time_pct\n2027-04-11,%d,97\n' "$n" \
    > "/srv/exports/$c-2027-04-11.csv"
done <<'L'
aldine 212
brightwell 340
nordhavn 158
L
chgrp reporting /srv/exports/*.csv
install -m 644 $S/exports-archive.cron /etc/cron.d/exports-archive

# "Let the analysts read the logs and restart the service."
install -m 440 $S/reporting.sudoers /etc/sudoers.d/reporting
visudo -c -q

# A copy of tar that can read any file, so the export needn't be root.
install -m 755 /usr/bin/tar /usr/local/bin/rtar
setcap cap_dac_override+ep /usr/local/bin/rtar

# The key reportd's copy job uses on bkp01 goes here (hosts-setup.sh).
install -d -m 750 -g reporting /opt/reports/.ssh

install -m 644 $S/10-rep01.conf /etc/ssh/sshd_config.d/10-rep01.conf
install -m 755 $S/nftables.conf /etc/nftables.conf
