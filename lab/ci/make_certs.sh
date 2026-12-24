#!/usr/bin/env bash
# make_certs.sh: the certificate for Chapter 22's code host,
# git.lab.test, signed by the lab CA from Chapter 3 (web01/tls).
# LAB USE ONLY: these keys are published with the book.
# Run from corvane-lab/lab/ci.
set -eu
docker run --rm -v "$PWD/tls:/t" -v "$PWD/../web01/tls:/ca:ro" -w /t \
  corvane-kali sh -c '
openssl req -newkey rsa:2048 -nodes -keyout git.key -out git.csr \
  -subj "/O=Corvane lab (LAB)/CN=git.lab.test" 2>/dev/null
{ echo "subjectAltName=DNS:git.lab.test,IP:10.10.70.90"
  echo "extendedKeyUsage=serverAuth"
  echo "basicConstraints=CA:FALSE"; } > ext.cnf
openssl x509 -req -in git.csr -CA /ca/ca.crt -CAkey /ca/ca.key \
  -CAcreateserial -CAserial /tmp/ca.srl -days 825 -sha256 \
  -extfile ext.cnf -out git.crt 2>/dev/null
rm -f git.csr ext.cnf
chmod 644 git.key git.crt'
ls tls
