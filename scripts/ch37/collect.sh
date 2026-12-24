#!/bin/bash
# collect.sh SERVER ACCOUNT: copy what an account wrote on a server in
# the last day into evidence/SERVER, with a fingerprint of every file
# and a line in the custody log. It reads. It changes nothing there.
s=$1; a=$2; d=evidence/$s
mkdir -p "$d"
./marta "$s" "ps -u $a -o pid,lstart,cmd" > "$d/processes.txt"
./marta "$s" "sudo find / -xdev -user $a -type f -mmin -1440 \
  ! -path '/proc/*' -printf '%TT %p\n' | sort" > "$d/written.txt"
cut -d' ' -f2- "$d/written.txt" | ./marta "$s" \
  "sudo tar -cf - -T - 2> /dev/null" | tar -xf - -C "$d"
(cd "$d" && find . -type f ! -name SHA256SUMS | sort |
  xargs sha256sum > SHA256SUMS)
echo "$(date -u +%FT%TZ) $s: $(wc -l < "$d/SHA256SUMS") files of" \
  "account $a, collected by $(id -un)@$(hostname)" >> evidence/custody.log
tail -1 evidence/custody.log
