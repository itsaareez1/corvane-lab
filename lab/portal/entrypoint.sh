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
  *) echo "unknown ROLE $ROLE" >&2; exit 1 ;;
esac
