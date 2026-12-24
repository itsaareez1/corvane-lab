#!/bin/bash
# Starts the part of the portal that ROLE names. LAB ONLY.
set -eu
case "${ROLE:-app}" in
  app)       # 2.15: the task runs as the portal user from the start,
             # as a Fargate task definition's "user" setting does
    exec setpriv --reuid portal --regid portal --init-groups \
      gunicorn --chdir /srv/portal \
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
  meta)      # Chapter 19: ECS's task metadata endpoint, 169.254.170.2
    exec gunicorn --chdir /srv/portal --workers 1 --bind 0.0.0.0:80 \
      --access-logfile - meta:app ;;
  rates)     # Chapter 19: the internal rate card service
    exec gunicorn --chdir /srv/portal --workers 1 --bind 0.0.0.0:80 \
      --access-logfile - rates:app ;;
  partnerapi)  # Chapter 20: the Partner API, api.corvane.example
    exec gunicorn --chdir /srv/portal --workers 2 --threads 16 \
      --bind 0.0.0.0:443 --certfile /etc/portal-tls/api.crt \
      --keyfile /etc/portal-tls/api.key --access-logfile - partnerapi:app ;;
  partnermigrate)  # Chapter 20: its migration job, run before a release
    exec python3 /srv/portal/partner_migrate.py ;;
  shop)      # Chapter 21: the shop, after its migration; live
             # updates (shop_ws.py) beside it, on port 8081
    python3 /srv/portal/shop_migrate.py
    setpriv --reuid portal --regid portal --init-groups \
      python3 /srv/portal/shop_ws.py &
    exec setpriv --reuid portal --regid portal --init-groups \
      gunicorn --chdir /srv/portal --workers 2 --threads 16 \
      --bind 0.0.0.0:8080 --forwarded-allow-ips 10.10.71.10 \
      --access-logfile - shop:app ;;
  paylab)    # Chapter 21: the payment provider's test mode, one worker
             # (it keeps payment sessions in memory)
    exec gunicorn --chdir /srv/portal --workers 1 --threads 4 \
      --bind 0.0.0.0:443 --certfile /etc/portal-tls/pay.crt \
      --keyfile /etc/portal-tls/pay.key --access-logfile - paylab:app ;;
  *) echo "unknown ROLE $ROLE" >&2; exit 1 ;;
esac
