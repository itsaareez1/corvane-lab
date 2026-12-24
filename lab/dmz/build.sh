#!/bin/bash
# Build-time setup for every role. LAB ONLY.
set -euxo pipefail
R=/srv/roles

# --- vpn01: a wildcard certificate from a lab "public" CA (as in Ch10)
mkdir -p /etc/vpn01/tls && cd /etc/vpn01/tls
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt \
  -subj "/C=GB/O=Example Trust Services Ltd/CN=Example OV TLS CA 2023" \
  -days 3650 2>/dev/null
openssl req -newkey rsa:2048 -nodes -keyout vpn.key -out vpn.csr \
  -subj "/C=XH/L=Port Halden/O=Corvane Logistics Ltd./CN=*.corvane.example"
printf 'subjectAltName=DNS:*.corvane.example,DNS:corvane.example\n' > san
openssl x509 -req -in vpn.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -not_before 20260120000000Z -not_after 20270221235959Z \
  -extfile san -out vpn.crt
cp $R/vpn01/nginx.conf /etc/nginx/sites-available/default

# --- stg-portal01: the certificate CT showed in Chapter 10 (expired
# 26 January 2027; nobody renewed it)
mkdir -p /etc/stg/tls && cd /etc/stg/tls
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt \
  -subj "/C=US/O=Example ACME Trust/CN=EAT R3" -days 3650 2>/dev/null
openssl req -newkey rsa:2048 -nodes -keyout stg.key -out stg.csr \
  -subj "/CN=staging-portal.corvane.example"
printf 'subjectAltName=DNS:staging-portal.corvane.example\n' > san
openssl x509 -req -in stg.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -not_before 20261028000000Z -not_after 20270126235959Z \
  -extfile san -out stg.crt
rm -f /etc/vpn01/tls/ca.key /etc/stg/tls/ca.key

# --- ns01
nsd-checkzone dmz.corvane.example $R/ns01/dmz.corvane.example.zone
nsd-checkzone 20.10.10.in-addr.arpa $R/ns01/20.10.10.in-addr.arpa.zone
nsd-checkzone 40.10.10.in-addr.arpa $R/ns01/40.10.10.in-addr.arpa.zone
nsd-checkconf $R/ns01/nsd.conf

# --- sftp02: users, Samba, OpenLDAP, SSH
add() { useradd -M -s "$3" -c "$2" "$1"; printf '%s\n%s\n' "$4" "$4" \
          | smbpasswd -s -a "$1"; }
add opsadmin "IT Operations admin" /bin/bash 'Ops-Transfer-2027'
add svc-transfer "Transfer sync service" /usr/sbin/nologin 'Sync-2027-transfer'
add carrier-nordfrakt "Nordfrakt AS" /usr/sbin/nologin 'nf-8Q2m-lab'
add carrier-velox "Velox Freight" /usr/sbin/nologin 'vx-3K7p-lab'
add carrier-kestrel "Kestrel Haulage Ltd." /usr/sbin/nologin 'Kestrel-Feb27!'
mkdir -p /srv/transfer /srv/manifests
cp $R/sftp02/transfer/* /srv/transfer/
echo "manifest archive placeholder" > /srv/manifests/2026-12.zip.txt
chown -R svc-transfer /srv/manifests
cp $R/sftp02/smb.conf /etc/samba/smb.conf
testparm -s /etc/samba/smb.conf >/dev/null
mkdir -p /var/lib/ldap-lab
slapadd -f $R/sftp02/slapd.conf -l $R/sftp02/data.ldif
chown -R openldap:openldap /var/lib/ldap-lab
cp $R/sftp02/sshd-lab.conf /etc/ssh/sshd_config.d/lab.conf
cp $R/sftp02/issue.net /etc/issue.net

# --- snmpd and xrdp need nothing more at build time
echo build done
