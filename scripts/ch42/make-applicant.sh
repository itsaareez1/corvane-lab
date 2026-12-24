#!/bin/bash
# make-applicant.sh: builds the folder "applicant", a small portfolio
# repository as an applicant might send it. Everything in it is made
# up for this chapter, the token included. Run it once.
set -e
cd "$(dirname "$0")"
[ -e applicant ] && { echo "applicant exists already"; exit 1; }
mkdir -p applicant/writeups applicant/tools
cd applicant
git init -q -b main .
git config user.name "Sindre Holm"
git config user.email "sindre@holm.example"
c() { GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" \
      git commit -q -m "$2"; }

cat > README.md <<'END'
# security-notes

Notes and tools by Sindre Holm.

- OSCP (in progress)
- Top 1% on a well-known training platform
- Tools I know: nmap, Burp Suite, sqlmap, Metasploit, BloodHound,
  Wireshark, hashcat, ffuf, nuclei, Ghidra, and many more

Contact: sindre@holm.example
END
cat > writeups/bookshop.md <<'END'
# Bookshop: from a search box to the admin page

## Permission

My own lab: a deliberately vulnerable shop that I run in a container
on my laptop, with no network beyond the laptop.

## Summary

The search box builds its SQL from what I type. With that I read the
users table, found the administrator's password hash, and saw that
the hash had no salt. I did not crack it: the point was made.

## Steps

1. A single quote in the search box gives a database error.
2. `' ORDER BY 4-- -` works and `5` fails, so the query has four
   columns.
3. A UNION query returns the table names, then the users table.

I spent an hour on the wrong idea first: I thought the error came
from the sort parameter, because it also changed the page. It did
not reach the database at all.

## Fix

A parameterized query. I changed the three lines in my copy and the
quote became an ordinary character.

## What I learned

To find out which parameter reaches the database before I build
anything on it.
END
git add -A; c "2027-03-02T19:14:00+01:00" "First write-up"

cat > tools/subenum.py <<'END'
#!/usr/bin/env python3
"""subenum.py DOMAIN: list subdomains from a DNS data service."""
import configparser
import sys

cfg = configparser.ConfigParser()
cfg.read("tools/config.ini")
print("would query", sys.argv[1], "with the token from config.ini")
END
printf '[service]\ntoken = %s\n' \
  "ghp_R7c2Kq9LmX4vT1bN8sZp3HdW6yUeA0JfGiOo" > tools/config.ini
git add -A; c "2027-04-11T22:40:00+02:00" "Add subdomain tool"

printf '[service]\ntoken = PUT-YOUR-TOKEN-HERE\n' > tools/config.ini
git add -A; c "2027-04-12T08:05:00+02:00" "Remove token"

cat > writeups/first-engagement.md <<'END'
# My first engagement

## Summary

During my internship at an IT service company I tested the network
of one of its customers, a dental practice with two sites. The
employer let me do the scan on my own on the Friday.

## Steps

1. The practice's router at 192.168.10.1 still had the password
   from the installer's label.
2. The patient system's server, PRAXIS-SRV01, shares a folder named
   "Roentgen" with everyone on the network.
3. The receptionist's PC had the booking system's password on a
   note; see the photo in my private folder.

## What I learned

Small customers have the same problems as big ones.
END
git add -A; c "2027-06-20T17:31:00+02:00" "Add engagement write-up"
echo "applicant: built, $(git rev-list --count HEAD) commits"
