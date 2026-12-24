
# Appendix Q: Evidence Collection Template

You need evidence for three reasons: to write the report, to let the client reproduce and fix what you found, and to show what you did and didn't do if anything is ever disputed. Evidence that you didn't plan for is evidence that you don't have. A screenshot can't be taken after the system has been fixed.

This appendix collects the forms and habits of Volume 1, Chapter 8, and of Chapters 38 to 40:

- **Q.1** the evidence plan, one paragraph of the rules of engagement,
- **Q.2** the folder, and how files are named,
- **Q.3** the command log,
- **Q.4** the header of an evidence file,
- **Q.5** the manifest of fingerprints,
- **Q.6** the ledger of what you leave on the client's systems,
- **Q.7** the custody record, for evidence that somebody else may rely on,
- **Q.8** sealing, keeping and destroying,
- **Q.9** the check at the end of each day.

Text in `[brackets]` is for you to replace.

> **Safety Note**
>
> A tester's evidence folder is one of the most dangerous collections of data about a client that exists: where the weaknesses are, which passwords worked, and samples of whatever was badly protected. It sits on a laptop that travels. So collect as little as proves each point, keep it encrypted from the first day, and give it a date on which it stops existing (39.8).

## Q.1 The Evidence Plan

> **Evidence plan: `[engagement number]`**
>
> - **Collected:** command logs; scan results, screenshots and listings that a finding needs. No file with personal data. Passwords and keys that work are noted as fact, account and place. The secret itself is told to `[name]` by voice and not kept.
> - **Time:** one clock, UTC, in every log and file name. Local time only in sentences written for the client.
> - **Fingerprints:** every evidence file at collection, into a manifest. Evidence files are made read-only, and copies are worked on.
> - **Kept:** on `[the firm's encrypted machines]` only. Never on a telephone, a private account or a storage service outside the firm. Read by `[lead]` and `[reviewer]`.
> - **Sealed:** on the day the report is final, `[date]`. The sealed file is opened once as a test.
> - **Destroyed:** on `[date]`, `[90]` days after the final report, with a one-page record to `[name]`. A hold needs `[name]`'s written word, a reason and an end.

| Kind of data | Collect | In the report | Kept until |
|--------------------------------------|---------------------------------------------|-------------|-------------------------------------|
| Engagement papers, notes, command logs | All | Summary | The retention date |
| Scan results, screenshots, responses | What a finding needs | Excerpts | The retention date |
| Passwords and keys that worked | The fact, the account, where it was found. Not the secret | Never in full | Told to the owner by voice. Not kept |
| Personal data met on the way | A listing that shows it's there. No content | Redacted | The retention date, as a listing only |
| Documents the client gave you | As given | Cited | Returned or destroyed at closing |

: Table Q-1. What goes into the folder, and what doesn't, after Table 39-9.

## Q.2 The Folder and the Names

One folder for each engagement, readable only by you, on an encrypted disk:

```text
[ENGAGEMENT]/
    admin/       authorization, rules, contacts, windows, ledger
    scope/       scope.txt, exclude.txt
    logs/        one file for each command, named by its UTC time
    evidence/    what findings rest on, with MANIFEST.sha256
    notes/       what you thought, and when
    report/      findings as files, drafts, the review record
```

Name evidence so that sorting by name sorts by time, and so that a file that has lost its folder still says what it is:

```text
[finding]-[YYYY-MM-DD]_[HHMM]_[what].txt
F21-2027-03-16_1449_export-90002.txt
F21-2027-03-18_0825_retest.txt
```

The second is the retest of the first. Evidence of a fix is named like evidence of a flaw, and it's kept next to it.

## Q.3 The Command Log

The terminal is where most evidence is made and where it's most easily lost. `logrun`, from Chapter 8's files, runs a command and saves everything it prints, with the command line, the host, the start and end in UTC, and the exit status. A saved file starts and ends like this:

```bash
root@kali:CORV-2027-01# head -3 logs/*nmap.log; tail -2 logs/*nmap.log
# start   2026-12-18T14:34:36Z
# host    kali 10.10.99.10 10.10.20.99
# command nmap -sn -n -iL scope/scope.txt --excludefile
  scope/exclude.txt
Nmap done: 254 IP addresses (5 hosts up) scanned in 1.88 seconds
# end     2026-12-18T14:34:38Z exit 0
```

Whatever you use for this, the test is the same. Could somebody else tell from your files alone what you ran, when, and what came back?

## Q.4 The Header of an Evidence File

Evidence gets separated from its report sooner or later, and then its first lines are all the context it has. Start every file with them:

```text
[engagement]  [finding]  [date and time, with the time zone]
[system, and its version]
[the account used, and whose it is]
[what was cut, and why: columns, lines, a secret]
$ [the command or request]
[what came back]
```

Chapter 40's evidence for one finding, as an example of all six lines:

```bash
root@kali:ch40# cat evidence/F21-2027-03-16_1449_export-90002.txt
CORV-2027-01  F21  16 March 2027, 14:49 (Port Halden)
Test copy, portal 2.14.2.
Signed in as adam.user (Pentest Company A, customer 90001).
First five columns only. Company B is a test company made for this test.

$ curl -s -b adam.jar \
    "$P/api/export?format=csv&customer_id=90002" | cut -d, -f1-5
customer_id,ref,origin,destination,carrier
90002,CVN-2611-06283,Leeds,Rotterdam,Nordfrakt AS
90002,CVN-2612-06260,Budapest,Oslo,Nordfrakt AS
90002,CVN-2612-06316,Manchester,Oslo,Skagen Linjer
90002,CVN-2612-06347,Port Halden DC1,Gothenburg,Brenner Transport
90002,CVN-2612-06365,Hamburg,Aarhus,Skagen Linjer
```

Three rules for what's inside:

- **As little as proves the point.** That a folder can be read is proved by a listing of the folder. A copy of the files in it proves nothing more.
- **Nothing that you'd have to report yourself if the laptop were stolen.** A password or a key is replaced by `[REDACTED]`, and the real value goes to its owner by another channel, once.
- **You never crop the evidence. You crop a copy.** The original stays as it was collected, with its fingerprint. In a picture, cut the secret out. A blur can sometimes be undone.

## Q.5 The Manifest

At the end of each testing day, write a fingerprint of every evidence file into a manifest:

```bash
root@kali:evidence# find . -type f \
    ! -name MANIFEST.sha256 -exec sha256sum {} + > MANIFEST.sha256
```

From then on, anybody can check that the files are the ones you collected:

```bash
root@kali:ch40# (cd evidence && sha256sum -c MANIFEST.sha256) | tail -3
F21-2027-03-18_0825_retest.txt: OK
F70-2027-04-12_1040_matrix.txt: OK
F70-2027-04-13_1505_retest.txt: OK
```

A fingerprint doesn't stop anybody from changing a file. It makes the change visible. That's only worth something if the manifest's own fingerprint is somewhere you don't control, so send it to the client's contact with the daily note (Chapter 8).

## Q.6 The Ledger

A test creates accounts, uploads files, changes records and logs in with found passwords. Each is a footprint on a system that isn't yours. The ledger has one line for everything you put there, written at the moment you do it, and closed when it's gone and somebody has checked (39.6).

| No. | Kind | System | What | Made | Gone | Checked by |
|-------|-------------------------------------|--------|--------------------------|--------------|-------------------|---------------------|
| `[L01]` | `[account / file / session / change]` | `[name]` | `[exactly what and where]` | `[date, time]` | `[date, time, how]` | `[the client's name]` |

: Table Q-2. One line of a ledger.

A login session belongs on the list, although it leaves no file. It leaves a line in the system's log, and your ledger is how an administrator learns in one telephone call that the stranger was you. Before the closing meeting, ask what's still open:

```bash
root@kali:NQ-2027-01# ledger.py open; echo "exit $?"
L01  account  wms01      test user pt-nq1, made by Mikkel for us
      STILL THERE
L03  file     file01     C:\Temp\pt-nq-proof.txt, 20 bytes, by pt-nq1
      STILL THERE
L04  change   booking    test booking 4471 for 9 July 03:00, marked TEST
      STILL THERE
3 of 4 still open
exit 1
```

## Q.7 The Custody Record

A test's evidence supports a report. An incident's evidence may have to support a claim against an insurer, a dismissal or a prosecution, and then a stranger must be able to check, without a gap, who had each item and what happened to it. That record is the chain of custody (38.10).

```text
CUSTODY RECORD                                case [number]
[Place]. All times UTC.

Taken by:   [name, company]
Reason:     [what was reported, by whom, when]
Machine:    [name, kind, user, address, host]

[ID-01]  [file name]
  taken [date, time] UTC, [size in bytes]
  [What it is. How it was taken, with which tool, and from where:
  from outside the machine where that's possible. What state the
  machine was in. That nobody logged in to it for this.]
  SHA-256:
  [fingerprint]

Kept:       [where the originals are, and who can read them]
Copies:     [how many, for whom, agreed when]

Hand-over
  [date, time]  [from] -> [to], by [how].
                Hashes checked on arrival by: [name, signature]
```

Take the items in the order in which they'd disappear (Table 38-6): memory and the state of the network first, then the disk, then the logs that other systems keep about this one. And work on a copy. An examiner who has changed the only original has an opinion left, and no evidence.

## Q.8 Sealing, Keeping, Destroying

When the report is delivered, the working folder is closed: every file is listed with its fingerprint, the folder is packed, the pack is encrypted, and the fingerprint of the result is written down somewhere else. The passphrase goes into the firm's password manager, not into a file next to the archive.

```bash
root@kali:NQ-2027-01# seal.sh ~/engagements/NQ-2027-01 ~/nq.pass
sealed NQ-2027-01: 15 files, 4128 bytes
sha256 4a1a834551aa2aadc3a0d1f3c1fb6ed16ef1069061272752ab766c2670c0f659
```

A sealed archive that can't be opened protects nothing, so open it once, as a test, without writing its contents to disk (39.8).

Then let a script remember the date:

```bash
root@kali:engagements# python3 ~/ch39/retention.py --today 2027-10-20
CORV-2027-01   ON HOLD   INC-2027-003 is open (D. Okafor, 7 June 2027)
DEMO-2026-03   NO DATE   nobody decided when this goes
NQ-2027-01     OVERDUE   by 8 days (was 2027-10-12)
```

The script deletes nothing, on purpose. Destruction is done by a person, on a day, with a record:

> **Record of destruction: `[engagement number]`**
>
> On `[date]` we destroyed all data of this engagement that we held: the sealed archive (SHA-256 `[fingerprint]`), the working folder, the report drafts in our mail, and our printed notes. Copies in our backups run out on `[date]`. We keep `[the final report, if the contract says so / nothing]`.
>
> Not destroyed, and why: `[nothing / what is on hold, at whose written request, until when]`.
>
> `[Name, role, date, signature]`

A hold stops the clock. It needs a name, a date and a reason, like an amendment, and it ends in writing too.

## Q.9 At the End of Each Day

| Done | Check | In this book |
|-----|------------------------------------------------------------------|-----------|
| | Every finding of the day has its evidence file, with a header | 40.3 |
| | No evidence file holds a secret in clear text, or more personal data than a listing | 39.8 |
| | The manifest is written, and its fingerprint has gone to the client's contact | Chapter 8 |
| | The ledger has a line for everything created today | 39.6 |
| | The daily note has gone out | 39.7 |
| | The laptop's disk is locked before it leaves the room | 39.8 |

: Table Q-3. Six checks, five minutes.

And at the close of the engagement: the ledger shows nothing open and the client has checked it, your access is gone, the folder is sealed and has been opened once, and the retention date is in the firm's calendar with a name next to it (39.10).

The companion repository has `logrun`, `ledger.py`, `seal.sh` and `retention.py`, and this appendix's forms as files.
