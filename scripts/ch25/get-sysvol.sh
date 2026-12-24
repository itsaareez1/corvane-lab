#!/bin/bash
# get-sysvol.sh DC: copy the domain's shared policies to ./sysvol,
# with your Kerberos ticket (kinit first). Reads only.
mkdir -p sysvol
smbclient --use-kerberos=required "//$1/sysvol" \
  -c "lcd sysvol; prompt off; recurse on; mget *" >/dev/null 2>&1
echo "$(find sysvol -type f | wc -l) files"
