#!/bin/bash
# Two certificate authorities: the lab's, which the app trusts, and the
# tester's, which it shouldn't.
cd "$(dirname "$0")/../keys" || exit
ca() { openssl req -x509 -newkey rsa:2048 -nodes -keyout $1.key -out $1.pem \
  -days 3650 -subj "/CN=$2" -addext "keyUsage=critical,keyCertSign,cRLSign" 2> /dev/null; }
leaf() { openssl req -newkey rsa:2048 -nodes -keyout $1.key -out $1.csr \
    -subj "/CN=app.corvane.example" 2> /dev/null
  openssl x509 -req -in $1.csr -CA $2.pem -CAkey $2.key -out $1.pem -days 390 \
    -extfile <(printf "subjectAltName=DNS:app.corvane.example\nauthorityKeyIdentifier=keyid\nsubjectKeyIdentifier=hash\n") 2> /dev/null; rm $1.csr; }
ca ca "Corvane Lab CA"; ca tester "PT Tester CA"
leaf server ca; leaf spare ca; leaf other ca; leaf tap tester
