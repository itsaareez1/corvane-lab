#!/bin/bash
# check_hardening.sh: checks sftp01 against the Chapter 4 checklist.
# Run from the corvane-lab/lab folder:   ./sftp01/check_hardening.sh
# Each line is PASS or FAIL, followed by the evidence: what the
# setting is right now. Read-only: it changes nothing on sftp01.
set -u
pass=0; fail=0
on_sftp01() { docker exec sftp01 bash -c "$1" 2>/dev/null; }
check() {  # check "<name>" "<test, succeeds when hardened>" "<show>"
  if on_sftp01 "$2" >/dev/null; then
    printf 'PASS  %s\n' "$1"; pass=$((pass+1))
  else
    printf 'FAIL  %s\n' "$1"; fail=$((fail+1))
  fi
  on_sftp01 "$3" | head -3 | sed 's/^/      /'
}
CARRIER="sshd -T -C user=carrier-velox,host=x,addr=10.10.20.99"
WW="find / -xdev -type d -perm -0002 ! -perm -1000 2>/dev/null"
CRON=/opt/corvane/archive-manifests.sh

echo "== sftp01 hardening check: $(date -u '+%Y-%m-%d %H:%M UTC')"
check "SSH: root login disabled" \
  "sshd -T | grep -qx 'permitrootlogin no'" \
  "sshd -T | grep '^permitrootlogin '"
check "SSH: password logins disabled" \
  "sshd -T | grep -qx 'passwordauthentication no'" \
  "sshd -T | grep '^passwordauthentication '"
check "SSH: carriers limited to SFTP in a chroot" \
  "[ \$($CARRIER | grep -E '^(forcecommand|chrootdirectory) ' | grep -vc ' none\$') = 2 ]" \
  "$CARRIER | grep -E '^(forcecommand|chrootdirectory) '"
check "sudo: no NOPASSWD rules" \
  "! grep -rqs NOPASSWD /etc/sudoers /etc/sudoers.d" \
  "grep -rs NOPASSWD /etc/sudoers /etc/sudoers.d || echo 'no NOPASSWD found'"
check "cron: root jobs run only root-owned, non-writable scripts" \
  "case \$(stat -c %U%a $CRON) in root755|root700) true;; *) false;; esac" \
  "stat -c '%U %a %n' $CRON"
check "files: no unexpected SUID binaries (find)" \
  "[ ! -u /usr/bin/find ]" \
  "stat -c '%A %n' /usr/bin/find"
check "files: no world-writable directories outside /tmp" \
  "[ -z \"\$($WW)\" ]" \
  "d=\$($WW); echo \"\${d:-none found}\""
check "accounts: weak 'svc-backup' account locked or removed" \
  "! getent passwd svc-backup >/dev/null || passwd -S svc-backup | grep -q ' L '" \
  "passwd -S svc-backup 2>/dev/null || echo 'svc-backup absent'"
check "firewall: nftables default-drop on input" \
  "nft list chain inet filter input | grep -q 'policy drop'" \
  "nft list chain inet filter input | grep -o 'policy [a-z]*' || echo 'no inet filter input chain'"
check "logging: rsyslog writing auth.log" \
  "systemctl is-active -q rsyslog && test -s /var/log/auth.log" \
  "echo \"rsyslog \$(systemctl is-active rsyslog); \$(ls -l /var/log/auth.log)\""

echo "== $pass passed, $fail failed"
[ "$fail" -eq 0 ]
