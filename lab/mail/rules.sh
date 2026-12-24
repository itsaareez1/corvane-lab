#!/bin/bash
# rules.sh 1|2: load the mail rules from before or after the change.
rm -f /etc/rspamd/local.d/*
cp /mail/rspamd/* /etc/rspamd/local.d/
[ "$1" = 2 ] && cp /mail/rspamd-v2/* /etc/rspamd/local.d/
(cat /usr/share/publicsuffix/public_suffix_list.dat; echo example) \
  > /etc/rspamd/suffixes.txt
# Nordlast's server has no rules of its own
[ "${DOMAIN:-}" ] && rm -f /etc/rspamd/local.d/multimap.conf
echo "$1" > /etc/mail-version
chmod 644 /etc/mail-version /etc/rspamd/local.d/*
