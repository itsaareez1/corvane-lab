#!/bin/bash
# mx01 and mx02: Postfix, rspamd, the mailboxes and the webmail page.
D=${DOMAIN:-corvane.example}
V=$(cat /etc/mail-version 2>/dev/null || echo 1)
bash /mail/rules.sh "$V"
id vmail >/dev/null 2>&1 || useradd -m -d /srv/mail vmail
mkdir -p /srv/mail && chown vmail /srv/mail
postconf -e "myhostname=$(hostname)" "mydestination=" \
  "mynetworks=127.0.0.0/8" "inet_protocols=ipv4" \
  "virtual_mailbox_domains=$D" \
  "virtual_mailbox_maps=regexp:/mail/postfix/mailboxes" \
  "virtual_transport=deliver" "relayhost=" \
  "deliver_destination_recipient_limit=1" \
  "smtpd_milters=inet:127.0.0.1:11332" "milter_default_action=tempfail" \
  "smtpd_recipient_restrictions=reject_unauth_destination" \
  "default_transport=error:the lab has no way out" \
  "maillog_file=/var/log/mail.log" "compatibility_level=3.10" \
  "smtpd_client_connection_rate_limit=0"
postconf -M "deliver/unix=deliver unix - n n - 8 pipe flags=DR \
  user=vmail argv=/usr/bin/python3 /mail/deliver.py \${recipient}"
cp /etc/resolv.conf /etc/hosts /etc/services /var/spool/postfix/etc/ 2>/dev/null
mkdir -p /run/rspamd && chown _rspamd /run/rspamd
rspamd -u _rspamd -g _rspamd
postfix start >/dev/null 2>&1
exec su -s /bin/bash vmail -c "exec python3 -u /mail/webmail.py"
