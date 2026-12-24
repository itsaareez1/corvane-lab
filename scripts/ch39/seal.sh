#!/bin/bash
# seal.sh ENGAGEMENT-FOLDER PASSPHRASE-FILE
# Close an engagement's working folder: list every file with its
# fingerprint, pack the folder, encrypt the pack, and note the
# fingerprint of the result. The folder itself is left alone; deleting
# it is a separate, deliberate step.
set -euo pipefail
umask 077                     # the sealed file is for you alone
dir=${1:?usage: seal.sh ENGAGEMENT-FOLDER PASSPHRASE-FILE}
pass=${2:?usage: seal.sh ENGAGEMENT-FOLDER PASSPHRASE-FILE}
id=$(basename "$dir")
cd "$(dirname "$dir")"
[ -s "$pass" ] || { echo "no passphrase in $pass" >&2; exit 1; }
( cd "$id" && find . -type f ! -name MANIFEST.sha256 -print0 |
  sort -z | xargs -0 sha256sum > MANIFEST.sha256 )
n=$(wc -l < "$id/MANIFEST.sha256")
tar -czf - "$id" |
  openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -salt \
    -pass "file:$pass" -out "$id.tar.gz.enc"
sum=$(sha256sum "$id.tar.gz.enc" | cut -d' ' -f1)
size=$(stat -c %s "$id.tar.gz.enc")
echo "sealed $id: $n files, $size bytes"
echo "sha256 $sum"
echo "$sum  $id.tar.gz.enc" > "$id.tar.gz.enc.sha256"
