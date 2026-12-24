#!/bin/bash
# Chapter 24: check rep01's findings again, as pt-audit, from kali-corp.
# F84 and F85 are read from the settings; the rest are tried. Nothing
# is changed on the server.
# Without a working login, every check would look FIXED.
ssh -n rep01 true || { echo "can't log in to rep01"; exit 1; }
r() { ssh -n rep01 "$1" 2>/dev/null; }
s() { if [ -n "$3" ]; then o=OPEN; else o=FIXED; fi
      printf '%s  %-5s  %s\n' "$1" $o "$2"; }
s F83 "analysts read any file as root with sudo less" \
  "$(r 'sudo -n less /var/log/reports/../../../etc/shadow | head -c 4')"
s F84 "root's cron job gives tar the analysts' file names" \
  "$(r 'grep -hE " root .*/srv/exports.*\*$" /etc/cron.d/*')"
s F85 "analysts can replace a program that runs as root" \
  "$(r 'test -w /opt/reports/bin && echo writable')"
s F86 "a tar that ignores file permissions" \
  "$(r '/usr/sbin/getcap /usr/local/bin/rtar')"
s F87 "the database password is readable" \
  "$(r 'grep -h PASSWORD /etc/reports/reportd.env')"
s F88 "the backup server's key is readable" \
  "$(r 'head -1 /opt/reports/.ssh/id_ed25519')"
s F89 "the contractor's account is still in sudo" \
  "$(r 'getent group sudo | grep ostrand')"
s F90 "SSH accepts passwords" \
  "$(ssh -o BatchMode=yes -o PreferredAuthentications=none rep01 2>&1 |
     grep password)"
s F91 "security updates don't install themselves" \
  "$(r 'dpkg-query -W unattended-upgrades >/dev/null 2>&1 || echo no')"
