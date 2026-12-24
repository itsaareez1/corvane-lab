#!/bin/sh
# Starts Gitea. The first time, it creates the database and the site
# administrator (the lab's stand-in for GitHub's own staff). ci-seed
# adds Corvane's organization, people and code.
set -e
C=/var/lib/gitea/custom/conf/app.ini
mkdir -p /var/lib/gitea/custom/conf /var/lib/gitea/data
[ -f $C ] || cp /etc/gitea/app.ini $C
gitea migrate -c $C >/dev/null 2>&1
gitea admin user list -c $C --admin 2>/dev/null | grep -q site-admin ||
  gitea admin user create -c $C --admin --username site-admin \
    --email site-admin@git.lab.test --password "$SITE_ADMIN_PASSWORD" \
    --must-change-password=false >/dev/null
exec gitea web -c $C
