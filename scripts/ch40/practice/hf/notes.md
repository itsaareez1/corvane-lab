# HF-2027-01, day notes, 26 to 30 July 2027

Raw notes, as written during the week. Not for the client. Times are
Port Halden's. Rules: version 1.0 of 22 July. Stian Berge on site
08:00 to 16:00.

## Mon 26 July (external)

- 09:10 start. 198.51.100.64/28: .65 firewall, .66 VPN, rest dead.
- .65: mgmt login page answers on 8443 from the internet!! Login form
  only, didn't try a single pw (rule 6). Stian: "I use it from home."
  ev: hf-07
- .66 VPN: banner gives firmware 7.2.3, built March 2023. Maker's
  site lists 2 advisories rated high since then. Not tested (rule 4:
  nothing that could restart the gateway). ev: hf-05
- track.haldenfreight.example NOT touched (excluded, shared server at
  Kystnett). Tell Liv again: needs Kystnett's consent or a copy.

## Tue 27 July (internal, office socket, test acct pt-hf1 = normal user)

- 10:20 file server, share "Felles": folder Sjaforer = scans of
  drivers' passports + licences, 212 files. Rights: "Domain Users".
  That includes the ~30 Halden Air Cargo people. Listed only, opened
  nothing (rule 8). ev: hf-03
- 11:05 same share, folder IT/scripts: nightly-report.ps1 has the tms
  database login in clear: user report, pw Sommer2027! . Stopped for
  the customs window 14:00 to 16:00, as agreed.
- 16:10 after the window, with Stian watching: that login works on
  tms01's database, and it's db_owner. Ran SELECT @@VERSION, nothing
  else. ev: hf-02
- wms (10.70.20.20): account tidewell, pw = the pattern from
  Tidewell's letter with this year (Tidewell-2027). 1 try by hand,
  in. Can change stock + print labels. CALLED STIAN 13:20 (critical
  rule), he changed it 13:45. Written notice 15:00. ev: hf-01

## Wed 28 July (Site 2, 08:00 to 15:00, no scanners at night)

- Scanners 10.70.30.0/24: each has a web page for settings, http, same
  PIN on all 14 (4471, it's on a sticker on the charging cradle).
  Page can change the server address the scanner talks to. Looked at
  one, changed nothing. ev: hf-06

## Thu 29 / Fri 30 July (month end: nothing inside. M365 review from
## exports, and log review with Stian on Friday)

- M365 tenant shared w/ Halden Air Cargo. 4 Global Admins: Stian,
  Liv, an old "admin@" and Jon Aasen (Air Cargo's director). Jon +
  admin@ have no second factor. Jon signed nothing with us, so:
  review of the export only. ev: hf-04
- dc01 security log: 20 MB, overwrites, oldest entry Tue 27 July
  06:12 when read on Fri 30 July 10:00. Nothing is sent anywhere.
  So ~3 days of memory. ev: hf-08
- Good: jump rebuilt, key-only, only from Tidewell's address (saw
  config with Stian). Backups: weekly copy to a disk that is taken
  off site, last restore test in March. Laptops encrypted.

## Fri 30 July, closing call with Stian 14:30

Ledger: test acct pt-hf1 disabled 14:40 by Stian. Nothing else left.
Liv wants: 1 page she can read to her board on 10 Aug, and "the
letter" for the customer by 6 Aug.
