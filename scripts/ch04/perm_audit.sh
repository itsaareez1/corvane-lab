#!/bin/bash
# perm_audit.sh: report risky file permissions on a Linux host.
# Usage: perm_audit.sh [start_dir]     (default: /)
# Exit code: 0 if nothing risky was found, 1 otherwise.

start=${1:-/}          # first argument, or / if none was given
findings=0

# Programs that are normally SUID on Debian, one per line.
# Anything else is reported. Adjust the list for the system
# you're checking.
expected="/usr/bin/chfn
/usr/bin/chsh
/usr/bin/gpasswd
/usr/bin/mount
/usr/bin/newgrp
/usr/bin/passwd
/usr/bin/su
/usr/bin/sudo
/usr/bin/umount
/usr/lib/dbus-1.0/dbus-daemon-launch-helper
/usr/lib/openssh/ssh-keysign"

report() {             # report <category> <path>
  printf '%-16s %s\n' "$1" "$2"
  findings=$((findings + 1))
}

# 1. Unexpected SUID programs
while read -r f; do
  if ! grep -qx "$f" <<< "$expected"; then
    report "SUID" "$f"
  fi
done < <(find "$start" -xdev -type f -perm -4000 2>/dev/null)

# 2. World-writable files, and directories without the sticky bit
while read -r f; do
  report "WORLD-WRITABLE" "$f"
done < <(find "$start" -xdev \( -type f -perm -0002 \) -o \
           \( -type d -perm -0002 ! -perm -1000 \) 2>/dev/null)

# 3. Root cron jobs whose script someone else can change
for job in /etc/crontab /etc/cron.d/*; do
  [ -f "$job" ] || continue
  # Fields: min hour day month weekday user command
  while read -r _ _ _ _ _ user cmd _; do
    [ "$user" = root ] && [ -f "$cmd" ] || continue
    if [ -n "$(find "$cmd" -perm /022 2>/dev/null)" ] ||
       [ "$(stat -c %U "$cmd")" != root ]; then
      report "CRON-WRITABLE" "$cmd (from $job)"
    fi
  done < <(grep -Ev '^\s*(#|$|[A-Z_]+=)' "$job")
done

echo "$findings finding(s)"
[ "$findings" -eq 0 ]
