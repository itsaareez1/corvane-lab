#!/bin/bash
# Starts the part of the portal that ROLE names. LAB ONLY.
set -eu
case "${ROLE:-app}" in
  app)
    exec gunicorn --chdir /srv/portal --user portal --group portal \
      --workers 2 --bind 0.0.0.0:8080 --forwarded-allow-ips 10.10.71.10 \
      --access-logfile - portal:app ;;
  s3)
    exec gunicorn --chdir /srv/portal --workers 2 --bind 0.0.0.0:443 \
      --certfile /etc/portal-tls/s3.crt --keyfile /etc/portal-tls/s3.key \
      --access-logfile - s3:app ;;
  mail)
    exec python3 /srv/portal/mailsink.py ;;
  idp)
    exec gunicorn --chdir /srv/portal --workers 2 --bind 0.0.0.0:443 \
      --certfile /etc/portal-tls/idp.crt --keyfile /etc/portal-tls/idp.key \
      --access-logfile - idp:app ;;
  ldaplab)   # Chapter 17 practice app: its own directory, then the app
    mkdir -p /run/slapd && chown openldap /run/slapd
    slapd -f /srv/ldaplab/slapd.conf -h "ldap://127.0.0.1/" \
      -u openldap -g openldap
    exec gunicorn --chdir /srv/ldaplab --workers 2 --bind 0.0.0.0:80 \
      --access-logfile - ldaplab:app ;;
  cdn)       # Chapter 18: the map vendor's CDN stand-in
    exec gunicorn --chdir /srv/portal --workers 2 --bind 0.0.0.0:443 \
      --certfile /etc/portal-tls/cdn.crt --keyfile /etc/portal-tls/cdn.key \
      --access-logfile - cdn:app ;;
  tester)    # Chapter 18: your own test site, tester.lab.test
    exec gunicorn --chdir /srv/portal --workers 1 --bind 0.0.0.0:443 \
      --certfile /etc/portal-tls/tester.crt \
      --keyfile /etc/portal-tls/tester.key \
      --access-logfile - tester:app ;;
  *) echo "unknown ROLE $ROLE" >&2; exit 1 ;;
esac
