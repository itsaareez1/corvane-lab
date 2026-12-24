#!/bin/bash
# Start the services for this container's ROLE, then wait.
set -u
R=/srv/roles
case "${ROLE:?set ROLE}" in
  vpn01)
    nginx
    MIBS= snmpd -f -Lo -C -c $R/vpn01/snmpd.conf &
    # Remote users reach servers through the VPN. This loop stands in
    # for their traffic, so vpn01 knows its neighbours there.
    while sleep 30; do
      for t in 10.10.40.30/3306 10.10.40.32/80; do
        timeout 2 bash -c "exec 3<>/dev/tcp/${t%/*}/${t#*/}" 2>/dev/null
      done
    done &
    ;;
  ns01)
    mkdir -p /run/nsd && chown nsd /run/nsd
    nsd -d -c $R/ns01/nsd.conf &
    ;;
  sftp02)
    mkdir -p /run/sshd /run/slapd && chown openldap /run/slapd
    /usr/sbin/sshd -D &
    smbd --foreground --no-process-group &
    command -v nmbd >/dev/null && nmbd --foreground --no-process-group &
    slapd -d 0 -f $R/sftp02/slapd.conf -h "ldap:///" \
          -u openldap -g openldap &
    ;;
  wms-ts01)
    make-ssl-cert generate-default-snakeoil --force-overwrite
    xrdp --nodaemon &
    ;;
  stg-portal01)
    cd $R/stg-portal01 && python3 app.py &
    ;;
  lbl-prn01)
    python3 -u $R/lbl-prn01/printer.py &
    ;;
  *) echo "unknown ROLE $ROLE" >&2; exit 1 ;;
esac
wait -n
echo "a service stopped; container exiting" >&2
