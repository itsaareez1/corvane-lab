#!/usr/bin/env bash
# make_certs.sh: the certificate for Chapter 20's Partner API,
# api.corvane.example, signed by the lab CA from Chapter 3
# (web01/tls). LAB USE ONLY: these keys are published with the book. Run from corvane-lab/lab/portal-rc4.
set -eu
docker run --rm -v "$PWD/tls:/t" -v "$PWD/../web01/tls:/ca:ro" -w /t \
  corvane-kali sh -c '
for spec in "api api.corvane.example 10.10.70.11"; do
  set -- $spec
  openssl req -newkey rsa:2048 -nodes -keyout $1.key -out $1.csr \
    -subj "/O=Corvane lab (LAB)/CN=$2" 2>/dev/null
  { echo "subjectAltName=DNS:$2,IP:$3"
    echo "extendedKeyUsage=serverAuth"
    echo "basicConstraints=CA:FALSE"; } > ext.cnf
  openssl x509 -req -in $1.csr -CA /ca/ca.crt -CAkey /ca/ca.key \
    -CAcreateserial -CAserial /tmp/ca.srl -days 825 -sha256 \
    -extfile ext.cnf -out $1.crt 2>/dev/null
  rm -f $1.csr ext.cnf
done
chmod 644 *.key *.crt'
ls -l tls
