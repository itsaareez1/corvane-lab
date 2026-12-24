#!/bin/bash
# The CA for the staff network, a certificate for the RADIUS server
# (built into wap02 in this lab) and one for Kari's laptop.
[ -s /pki/ca.pem ] && exit
cd /pki || exit
c() { openssl req -newkey rsa:2048 -nodes -keyout "$1.key" -subj "$2" \
        -out "$1.csr" 2>/dev/null
      openssl x509 -req -in "$1.csr" -CA ca.tmp -CAkey ca.key -days 365 \
        -CAcreateserial -extfile <(printf '%s\n' "$3") \
        -out "$1.pem" 2>/dev/null; }
openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -keyout ca.key \
  -subj "/O=Corvane Logistics/CN=Corvane Wi-Fi CA" -out ca.tmp 2>/dev/null
c radius "/CN=radius.corp.corvane.example" \
  $'subjectAltName=DNS:radius.corp.corvane.example\nextendedKeyUsage=serverAuth'
c lt-kmoen "/CN=lt-kmoen.corp.corvane.example" 'extendedKeyUsage=clientAuth'
chmod 644 ./*; mv ca.tmp ca.pem
