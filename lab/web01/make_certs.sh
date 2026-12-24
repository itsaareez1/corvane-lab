#!/usr/bin/env bash
# make_certs.sh: build the lab's own certificate authority and a
# certificate for Corvane's portal. LAB USE ONLY: these keys are
# published with the book. Run from corvane-lab/lab.
# The repository already contains the output; you only need this
# script if you want to make your own.
set -eu
cd "$(dirname "$0")/tls"
docker run --rm -v "$PWD:/t" -w /t corvane-kali sh -c '
openssl req -x509 -newkey rsa:3072 -nodes -days 3650 \
  -keyout ca.key -out ca.crt \
  -subj "/O=Corvane Logistics Ltd (LAB)/CN=Corvane Lab Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign"
openssl req -newkey rsa:2048 -nodes -keyout portal.key \
  -out portal.csr \
  -subj "/O=Corvane Logistics Ltd (LAB)/CN=portal.corvane.example"
{ echo "subjectAltName=DNS:portal.corvane.example,DNS:web01,\
IP:10.10.20.15"
  echo "extendedKeyUsage=serverAuth"
  echo "basicConstraints=CA:FALSE"; } > ext.cnf
openssl x509 -req -in portal.csr -CA ca.crt -CAkey ca.key \
  -CAcreateserial -days 825 -sha256 -extfile ext.cnf \
  -out portal.crt
rm -f portal.csr ext.cnf ca.srl
chmod 644 *.key *.crt'
ls -l
