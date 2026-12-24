#!/bin/bash
# Chapter 24, Marta's preparations. Run on the host, once the lab is
# up; running it again is safe. It
#  - makes your key on kali-corp and allows it for pt-audit on both
#    servers (pt-audit has no password)
#  - makes the key rep01's copy job uses on bkp01
#  - makes the reporting tool's database account on db01
#  - puts the Trivy database from Chapter 22's runner image on
#    kali-corp, so nothing is downloaded
set -euo pipefail
k() { docker exec -i kali-corp bash -c "$1"; }

k 'mkdir -p /root/ch24 && cd /root/.ssh 2>/dev/null || install -d -m 700 /root/.ssh
   [ -f /root/.ssh/id_ed25519 ] ||
     ssh-keygen -q -t ed25519 -N "" -C "pt-audit test laptop" \
       -f /root/.ssh/id_ed25519
   cat > /root/.ssh/config <<C
Host rep01
  HostName 10.10.40.60
Host bkp01
  HostName 10.10.40.45
Host rep01 bkp01
  User pt-audit
  StrictHostKeyChecking accept-new
C
   ssh-keygen -q -R 10.10.40.60 >/dev/null 2>&1
   ssh-keygen -q -R 10.10.40.45 >/dev/null 2>&1; true'
pub=$(k 'cat /root/.ssh/id_ed25519.pub')
for h in rep01 bkp01; do
  docker exec -i "$h" bash -c "
    install -d -m 700 -o pt-audit -g pt-audit /home/pt-audit/.ssh
    echo '$pub' > /home/pt-audit/.ssh/authorized_keys
    chown pt-audit: /home/pt-audit/.ssh/authorized_keys
    chmod 600 /home/pt-audit/.ssh/authorized_keys"
done

docker exec rep01 bash -c '
  f=/opt/reports/.ssh/id_ed25519
  [ -f $f ] || ssh-keygen -q -t ed25519 -N "" -C svc-reports@rep01 -f $f
  chown root:reporting $f && chmod 640 $f'
copy=$(docker exec rep01 cat /opt/reports/.ssh/id_ed25519.pub)
docker exec bkp01 bash -c "
  echo '$copy' > /home/svc-reports/.ssh/authorized_keys
  chown svc-reports: /home/svc-reports/.ssh/authorized_keys
  chmod 600 /home/svc-reports/.ssh/authorized_keys"

docker exec -i db01 sh -c 'mariadb -uroot -p"$MARIADB_ROOT_PASSWORD"' <<'S'
CREATE DATABASE IF NOT EXISTS portal_copy;
CREATE OR REPLACE USER reports@'%' IDENTIFIED BY 'Rapport-0824';
GRANT ALL PRIVILEGES ON *.* TO reports@'%';
S

if ! k 'test -s /root/.cache/trivy/db/trivy.db'; then
  k 'mkdir -p /root/.cache/trivy'
  docker run --rm --entrypoint tar corvane-ci-runner:6.2.1 \
      -C /home/runner/.cache/trivy -cf - db \
    | k 'tar -C /root/.cache/trivy --no-same-owner -xf -'
fi
echo "ready: rep01 and bkp01"
