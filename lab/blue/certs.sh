#!/bin/bash
# certs.sh DIR: a small certificate authority and four certificates for
# the lab's Wazuh. Run once; the results are in wazuh/certs.
# LAB ONLY: these keys are published with the book. Never reuse them.
set -eu
cd "$1"
S="/C=US/L=California/O=Wazuh/OU=Wazuh"
openssl req -x509 -new -nodes -newkey rsa:2048 -days 3650 \
  -keyout root-ca.key -out root-ca.pem -subj "$S/CN=Corvane lab CA" \
  -addext basicConstraints=critical,CA:TRUE \
  -addext keyUsage=critical,keyCertSign,cRLSign 2> /dev/null
for n in admin wazuh.indexer wazuh.manager wazuh.dashboard; do
  openssl req -new -nodes -newkey rsa:2048 -keyout $n-key.pem \
    -out $n.csr -subj "$S/CN=$n" 2> /dev/null
  printf 'subjectAltName=DNS:%s,DNS:siem01\nkeyUsage=%s\n' $n \
    digitalSignature,keyEncipherment > $n.ext
  openssl x509 -req -in $n.csr -CA root-ca.pem -CAkey root-ca.key \
    -CAcreateserial -days 3650 -sha256 -extfile $n.ext -out $n.pem \
    2> /dev/null
  rm $n.csr $n.ext
done
chmod 644 ./*.pem
echo "certificates written: $(ls ./*.pem | wc -l) files"
