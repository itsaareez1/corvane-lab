#!/bin/bash
# Chapters 14 to 22: the portal lab, one chapter on top of the other.
. "$(dirname "$0")/lib.sh"
P="-f compose.yaml -f compose.portal.yaml"
O17="$P -f compose.ch17.yaml"; O18="$O17 -f compose.ch18.yaml"
O19="$O18 -f compose.ch19.yaml"; O20="$O19 -f compose.ch20.yaml"
O21="$O20 -f compose.ch21.yaml"; O22="$O21 -f compose.ch22.yaml"

# web: the portal answers through its load balancer
web() {
  local i code=none
  for i in $(seq 40); do
    code=$(docker exec kali curl -sk -o /dev/null -w '%{http_code}' \
      https://portal.corvane.example/ 2>/dev/null) || true
    case $code in 2*|3*) note "the portal answers ($code)"; return 0;; esac
    sleep 5
  done
  echo "the portal didn't answer: $code"; return 1
}
sql() {
  docker exec -i portal-db sh -c \
    'exec mariadb -uroot -p"$MARIADB_ROOT_PASSWORD" portal' \
    < ../scripts/ch16/mfa-adam.sql
}

base() {
  docker compose up -d --build
  docker compose --profile ch10 --profile ch11 --profile ch12 build
  sudo ./host_firewall.sh on; verify
}
ch14() {
  docker compose $P up -d kali gateway portal-db portal-app-1 \
    portal-app-2 portal-lb portal-s3 portal-mail
  docker cp web01/tls/ca.crt \
    kali:/usr/local/share/ca-certificates/corvane-lab-ca.crt
  docker exec kali update-ca-certificates
  into kali ch14
  running portal-lb portal-app-1 portal-app-2 portal-db portal-s3 portal-mail
  web
}
ch15() {
  docker compose $P build kali
  docker compose $P -f compose.ch15.yaml up -d kali
  note "$(docker exec kali dpkg-query -W -f='${Package} ${Version}, ' \
    burpsuite zaproxy ffuf dirb firefox-esr)"
  docker compose $P build portal-app-1
  docker compose $P up -d portal-app-1 portal-app-2
  into kali ch15
  web
}
ch16() {
  docker compose $P build portal-app-1
  docker compose $P up -d portal-idp portal-app-1 portal-app-2
  sql
  into kali ch16
  running portal-idp portal-app-1 portal-app-2
  web
}
ch17() {
  docker compose $O17 build portal-app-1 ldap-lab
  docker compose $O17 up -d portal-docdb portal-app-1 portal-app-2 ldap-lab
  sql
  into kali ch17
  running portal-docdb ldap-lab portal-app-1 portal-app-2
  web
}
ch18() {
  docker compose $O18 build portal-app-1
  docker compose $O18 up -d portal-app-1 portal-app-2 portal-cdn tester
  into kali ch18
  running portal-cdn tester portal-app-1 portal-app-2
  web
}
ch19() {
  docker compose $O19 build portal-app-1
  docker compose $O19 up -d portal-app-1 portal-app-2 portal-meta \
    portal-rates tester
  into kali ch19
  running portal-meta portal-rates tester portal-app-1 portal-app-2
  web
}
ch20() {
  docker compose $O20 build portal-app-1
  docker compose $O20 up -d portal-app-1 portal-app-2 partner-api
  into kali ch20
  running partner-api portal-app-1 portal-app-2
  for i in $(seq 30); do
    [ "$(docker inspect -f '{{.State.Status}}' partner-migrate)" = exited ] &&
      break
    sleep 2
  done
  note "partner-migrate ended with $(docker inspect -f '{{.State.ExitCode}}' \
    partner-migrate)"
  [ "$(docker inspect -f '{{.State.ExitCode}}' partner-migrate)" = 0 ]
  web
}
ch21() {
  docker compose $O21 build portal-app-1 labels
  docker compose $O21 up -d portal-app-1 portal-app-2 partner-api \
    portal-lb shop paylab labels
  into kali ch21
  running shop paylab labels partner-api portal-lb
  web
}
ch22() {
  ( cd ci && ARCH=amd64 ./fetch.sh )           # as the chapter says for x86
  docker compose $O22 build --build-arg ARCH=amd64 ci-git ci-runner01
  docker compose $O22 up -d ci-git ci-seed ci-runner01
  for i in $(seq 60); do
    [ "$(docker inspect -f '{{.State.Status}}' ci-seed)" = exited ] && break
    sleep 5
  done
  note "ci-seed ended with $(docker inspect -f '{{.State.ExitCode}}' ci-seed)"
  [ "$(docker inspect -f '{{.State.ExitCode}}' ci-seed)" = 0 ]
  ../scripts/ch22/kali-tools.sh
  docker exec kali mkdir -p /root/ch22
  docker cp ../scripts/ch22/. kali:/root/ch22/
  docker cp ../scripts/ch21/ben.json kali:/root/ch22/
  running ci-git ci-runner01
}

first base
for c in 14 15 16 17 18 19 20 21 22; do stage ch$c ch$c; done
finish
