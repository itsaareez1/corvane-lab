#!/bin/bash
# Chapter 24: the settings that need root to read, as key=value lines.
# Marta runs it and sends you the output; it changes nothing. In the
# lab, you run it for her on the host:
#   docker exec -i rep01 bash -s < marta-facts.sh > rep01.facts
sshd -T | awk '/^(permitrootlogin|passwordauthentication|x11forwarding|maxauthtries) /{print "ssh." $1 "=" $2}'
awk '/^(PASS_MAX_DAYS|ENCRYPT_METHOD)/{print "login." tolower($1) "=" $2}' \
  /etc/login.defs
echo "sudo.nopasswd_rules=$(grep -rhE '^[^#].*NOPASSWD' /etc/sudoers \
  /etc/sudoers.d | wc -l)"
echo "sudo.log_remote=$(grep -rhE '^[^#].*auth.*@' /etc/rsyslog.conf \
  /etc/rsyslog.d 2>/dev/null | grep -oE '@[0-9.]+' | tr -d @ | head -1)"
n=0
for u in $(awk -F: '$7 !~ /(nologin|false|sync)$/ {print $1}' /etc/passwd)
do
  h=$(awk -F: -v u="$u" '$1 == u {print $2}' /etc/shadow)
  case $h in '$'*) ;; *) continue ;; esac      # no usable password
  last=$(awk -F: -v u="$u" '$1 == u {print $3}' /etc/shadow)
  age=$(( $(date +%s) / 86400 - last ))
  echo "account.$u.password_age_days=$age"
  [ "$age" -gt 365 ] && n=$((n + 1))
done
echo "accounts.password_over_365_days=$n"
echo "accounts.uid0=$(awk -F: '$3 == 0' /etc/passwd | wc -l)"
dpkg-query -W -f '${Status}' unattended-upgrades 2>/dev/null |
  grep -q 'ok installed' && s=yes || s=no
echo "patch.unattended_upgrades=$s"
echo "patch.last_apt_run=$(grep -h Start-Date /var/log/apt/history.log |
  tail -1 | awk '{print $2}')"
echo "firewall.input_policy=$(nft list ruleset 2>/dev/null |
  grep -A1 'chain input' | grep -oE 'policy [a-z]+' | cut -d' ' -f2)"
r=0
for u in /etc/systemd/system/*.service; do
  [ -f "$u" ] && [ ! -L "$u" ] && grep -q '^ExecStart=/opt' "$u" || continue
  # Ask systemd, because a drop-in file can set User= too.
  who=$(systemctl show -p User --value "$(basename "$u")")
  if [ -z "$who" ] || [ "$who" = root ]; then r=$((r + 1)); fi
done
echo "services.own_software_as_root=$r"
