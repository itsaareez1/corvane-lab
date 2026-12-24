#!/bin/bash
# Chapter 24: what an ordinary account can learn about a Linux server.
# Read-only: it writes nothing on the server. Run it over SSH and keep
# the output on your side:
#   ssh rep01 bash -s < collect.sh > rep01-user.txt
t() { printf '\n== %s\n' "$1"; }
t "who and where"
id; hostname; grep PRETTY_NAME /etc/os-release; uname -sr
t "groups that give rights"
getent group sudo adm docker lxd disk shadow reporting operators backup
t "sudo rules for this account"
sudo -n -l 2>/dev/null | sed -n '/may run/,$p'
t "SUID and SGID programs not from a package"
find / -xdev -type f \( -perm -4000 -o -perm -2000 \) 2>/dev/null |
  while read -r f; do
    dpkg-query -S "$f" >/dev/null 2>&1 ||
      dpkg-query -S "${f#/usr}" >/dev/null 2>&1 || ls -l "$f"
  done
t "file capabilities"
/usr/sbin/getcap -r / 2>/dev/null
t "writable outside your home"
find / -xdev \( -path /proc -o -path /sys -o -path "$HOME" \) -prune -o \
  -writable \( -type f -o -type d \) -print 2>/dev/null |
  grep -vE '^/(tmp|var/tmp)(/|$)'
t "cron"
grep -hvE '^(#|$)' /etc/crontab /etc/cron.d/* 2>/dev/null
t "services not from a package"
for u in /etc/systemd/system/*.service /etc/systemd/system/*.timer; do
  if [ -f "$u" ] && [ ! -L "$u" ]; then
    echo "$u"; grep -hE '^(User|ExecStart|EnvironmentFile|OnCal)' "$u"
  fi
done
t "listening ports"
ss -tuln | awk 'NR > 1 {print $1, $5}' | grep -v 127.0.0.11 | sort -u   # Docker's DNS
t "readable files that look like secrets"
grep -rIlE '(PASSWORD|PASSWD|SECRET|TOKEN)[A-Z_]*=' \
  /etc /opt /srv /home 2>/dev/null
find /etc /opt /srv /home -readable -type f \( -name 'id_*' \
  -o -name '*.pem' -o -name '*.key' -o -name '.*_history' \) \
  ! -name '*.pub' ! -path "$HOME/*" 2>/dev/null
