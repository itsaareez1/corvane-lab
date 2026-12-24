#!/bin/bash
# file01's folders and its local administrator. LAB ONLY.
set -u
mkdir -p /srv/{templates,finance/2027-Q2,scans,cdrive/Windows}
echo "Corvane letter template" > /srv/templates/letter.dotx.txt
cat > /srv/finance/payment-run-2027-04-15.csv <<'F'
supplier,iban,amount,currency
Skagen Linjer,EX00 0000 0000 0000 01,184200.00,EUR
Velox Freight,EX00 0000 0000 0000 02,96410.50,EUR
F
echo "Q2 budget, draft" > /srv/finance/2027-Q2/budget.txt
chmod -R 777 /srv/finance /srv/scans
useradd -M -s /usr/sbin/nologin corvadmin 2>/dev/null
printf 'Halden-Lokal-13\nHalden-Lokal-13\n' \
  | smbpasswd -s -a corvadmin >/dev/null
