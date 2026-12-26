#!/bin/bash
# Chapters 3 to 13 (Chapter 5 is Windows and isn't here).
. "$(dirname "$0")/lib.sh"

ch03() {
  docker compose up -d --build
  sudo ./host_firewall.sh on
  verify
  docker cp web01/tls/ca.crt kali:/root/corvane-ca.crt
}
ch04() { running sftp01; docker exec sftp01 true; verify; }
ch06() {
  docker exec kali mkdir -p /root/work
  docker cp ../scripts/ch06/examples/. kali:/root/work/
  note "PowerShell in Kali: $(docker exec kali pwsh -Version)"
}
ch07() {
  docker compose restart web01
  sleep 5
  verify
  docker exec kali mkdir -p /root/crypto
  docker cp ../scripts/ch07/. kali:/root/crypto/
  docker cp web01/tls/ca.crt kali:/root/corvane-ca.crt
  note "$(docker exec kali openssl version | cut -d' ' -f1-2)"
}
ch08() {
  verify
  into kali ch08
  docker exec kali install -m 755 /root/ch08/logrun /usr/local/bin/logrun
}
ch09() {
  docker compose up -d --build kali
  verify
  into kali ch09
  ( cd ../scripts/ch09
    ./threat-dragon.sh start
    for i in $(seq 30); do
      curl -sf -o /dev/null http://127.0.0.1:8090 && break; sleep 2
    done
    curl -sf -o /dev/null http://127.0.0.1:8090
    ./threat-dragon.sh stop )
  note "Threat Dragon answered on port 8090"
}
ch10() {
  docker compose up -d --build inet kali gateway
  verify
  if docker exec inet python3 -c 'import urllib.request as u
u.urlopen("http://example.com", timeout=5)' > /dev/null 2>&1; then
    note "inet reached the real example.com"
  else
    note "inet has no way out to the real internet"
  fi
  into kali ch10
}
ch11() {
  docker compose up -d --build vpn01 ns01 sftp02 wms-ts01 stg-portal01 \
    lbl-prn01
  docker cp ../scripts/ch11/sftp01-nftables.conf sftp01:/etc/nftables.conf
  docker exec sftp01 nft -f /etc/nftables.conf
  note "drop rules on sftp01: $(docker exec sftp01 nft list chain inet \
    filter input | grep -c drop)"
  verify
  docker exec kali mkdir -p /root/ch11
  docker cp ../scripts/ch08/scope.txt kali:/root/ch11/
  docker cp ../scripts/ch08/exclude.txt kali:/root/ch11/
  docker cp ../scripts/ch11/. kali:/root/ch11/
}
ch12() {
  docker compose up -d --build ftp01
  verify
  docker exec kali mkdir -p /root/ch12/scans
  docker cp ../scripts/ch12/. kali:/root/ch12/
  docker exec kali chmod 600 /root/ch12/svc-scan_ed25519
  note "Greenbone and Nessus not started"
}
ch13() {
  docker compose -f compose.yaml -f compose.ch13.yaml up -d \
    vpn01 ns01 sftp02 stg-portal01
  docker compose stop ftp01
  verify
  docker compose build kali
  docker compose up -d kali
  docker exec kali mkdir -p /root/ch13/images
  docker cp ../scripts/ch13/. kali:/root/ch13/
  docker save corvane-dmz | docker exec -i -w /root/ch13/images \
    kali sh -c "cat > corvane-dmz.tar"
  docker save corvane-sftp01 | docker exec -i -w /root/ch13/images \
    kali sh -c "cat > corvane-sftp01.tar"
  note "$(docker exec kali trivy --version | head -1)"
}

for c in 03 04 06 07 08 09 10 11 12 13; do stage ch$c ch$c; done
finish
