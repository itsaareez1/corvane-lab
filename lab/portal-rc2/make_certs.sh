#!/usr/bin/env bash
# make_certs.sh: certificates for Chapter 18's two new sites, the map
# vendor's CDN stand-in and your test site, signed by the lab CA from
# Chapter 3 (web01/tls). LAB USE ONLY: these keys are published with
# the book. Run from corvane-lab/lab/portal-rc2.
set -eu
docker run --rm -v "$PWD/tls:/t" -v "$PWD/../web01/tls:/ca:ro" -w /t \
  corvane-kali sh -c '
for spec in "cdn cdn.lab.test 10.10.70.70" \
            "tester tester.lab.test 10.10.70.98"; do
  set -- $spec
  alt=""; [ $1 = tester ] && alt=",DNS:tester.corvane.example"
  openssl req -newkey rsa:2048 -nodes -keyout $1.key -out $1.csr \
    -subj "/O=Corvane lab (LAB)/CN=$2" 2>/dev/null
  { echo "subjectAltName=DNS:$2$alt,IP:$3"
    echo "extendedKeyUsage=serverAuth"
    echo "basicConstraints=CA:FALSE"; } > ext.cnf
  openssl x509 -req -in $1.csr -CA /ca/ca.crt -CAkey /ca/ca.key \
    -CAcreateserial -CAserial /tmp/ca.srl -days 825 -sha256 \
    -extfile ext.cnf -out $1.crt 2>/dev/null
  rm -f $1.csr ext.cnf
done
chmod 644 *.key *.crt'
ls -l tls
