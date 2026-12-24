#!/bin/bash
# Runs once at the first start. LAB ONLY: misconfigured on purpose.
set -eu
[ -e /etc/role.done ] && exit 0
K=/root/keys

account() {            # account NAME "COMMENT": a key-only account
  useradd -m -s /bin/bash -c "$2" "$1"
  install -d -m 700 -o "$1" -g "$1" "/home/$1/.ssh"
}
allow() {              # allow NAME KEY.pub: may log in with this key
  cat "$K/$2" >> "/home/$1/.ssh/authorized_keys"
  chown "$1:$1" "/home/$1/.ssh/authorized_keys"
  chmod 600 "/home/$1/.ssh/authorized_keys"
}
install -d -m 700 -o mlindqvist -g mlindqvist /home/mlindqvist/.ssh
allow mlindqvist marta.pub

case $(hostname) in
jump01)
  account tidewell "Tidewell Systems, supplier of the WMS"
  echo 'tidewell:Tidewell-2023' | chpasswd          # lab only
  allow tidewell tidewell.pub
  # The copy job used to run here until 2025. Nobody removed its key.
  install -d -m 755 /opt/copyjob
  install -m 644 $K/copyjob /opt/copyjob/copyjob.key
  cat > /opt/copyjob/copy.sh <<'C'
#!/bin/bash
# Nightly copy of the dispatch share to bkp01. Moved to file01 in 2025.
KEY=/opt/copyjob/copyjob.key        # logs in as svc-copy
scp -qi $KEY svc-copy@file01:/srv/share/dispatch/* /tmp/copy/
scp -qi $KEY /tmp/copy/* svc-copy@bkp01:/srv/backups/file01/
C
  chmod 755 /opt/copyjob/copy.sh
  ;;
file01)
  account svc-copy "Nightly copy job"
  allow svc-copy copyjob.pub
  install -m 600 -o svc-copy -g svc-copy $K/copyjob \
    /home/svc-copy/.ssh/id_ed25519
  account wms "Warehouse system, reads the pick lists"
  allow wms wms.pub
  groupadd -f dispatch
  usermod -aG dispatch svc-copy
  usermod -aG dispatch wms
  install -d -m 2775 -g dispatch /srv/share/dispatch /srv/share/it
  for i in $(seq -w 1 40); do
    printf 'wave 27%s;parcels %d;gate %d\n' "$i" \
      $((900 + 10#$i * 37 % 400)) $((10#$i % 9 + 1)) \
      > /srv/share/dispatch/picklist-$i.csv
  done
  printf 'Emergency plan, version 4\nPhone list: page 2\n' \
    > /srv/share/it/emergency-plan.txt
  chgrp -R dispatch /srv/share; chmod -R g+rwX /srv/share
  cat > /usr/local/bin/nightly-copy <<'C'
#!/bin/bash
# Pushes the pick lists to the backup server.
f=/tmp/dispatch-$(date +%H%M%S).tgz
tar -czf "$f" -C /srv/share dispatch it
scp -q -o StrictHostKeyChecking=accept-new "$f" \
  bkp01:/srv/backups/file01/
rm "$f"
C
  chmod 755 /usr/local/bin/nightly-copy
  echo 'FOLDERS=/srv/share/dispatch' > /etc/filewatch.conf
  ;;
bkp01)
  account svc-copy "Nightly copy job"
  allow svc-copy copyjob.pub
  install -d -m 755 /srv/backups
  install -d -m 755 -o svc-copy -g svc-copy /srv/backups/file01
  for d in 2027-05-30 2027-05-31 2027-06-01; do
    head -c 20000 /dev/zero | gzip > /srv/backups/file01/dispatch-$d.tgz
    touch -d "$d 23:10" /srv/backups/file01/dispatch-$d.tgz
  done
  chown svc-copy: /srv/backups/file01/*
  echo 'FOLDERS=/srv/backups/file01' > /etc/filewatch.conf
  ;;
esac
chmod 755 /home/*
touch /etc/role.done
