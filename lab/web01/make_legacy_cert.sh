#!/usr/bin/env bash
# make_legacy_cert.sh: the deliberately weak certificate for the old
# carrier site on web01:8443 (Chapter 7). 1024-bit RSA, signed with
# SHA-1, expired in 2024. LAB USE ONLY. The repository already
# contains the output. Run from corvane-lab/lab.
set -eu
cd "$(dirname "$0")/tls"
docker run --rm -v "$PWD:/t" -w /t corvane-kali sh -c '
openssl req -newkey rsa:1024 -nodes -keyout carriers.key \
  -out carriers.csr \
  -subj "/O=Corvane Logistics Ltd (LAB)/CN=carriers.corvane.example"
{ echo "subjectAltName=DNS:carriers.corvane.example,DNS:web01"
  echo "extendedKeyUsage=serverAuth"
  echo "basicConstraints=CA:FALSE"; } > ext.cnf
openssl x509 -req -in carriers.csr -CA ca.crt -CAkey ca.key \
  -CAcreateserial -sha1 -extfile ext.cnf \
  -not_before 20190301000000Z -not_after 20240301000000Z \
  -out carriers.crt
rm -f carriers.csr ext.cnf ca.srl
chmod 644 carriers.key carriers.crt'
ls -l carriers.*
