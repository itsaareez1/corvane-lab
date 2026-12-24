# Range Challenge 5: The Overnight Admin

**Chapter:** 5, Windows Operating Systems and Administration
**Difficulty:** Starter
**Needs:** Kali (any recent image). No Windows machine and no lab
targets: this challenge is analysis only, so you can do it even if
you couldn't build the Chapter 5 practical lab.

## The brief

Marta Lindqvist, Corvane's IT operations manager, found an
administrator account on a Windows server that nobody remembers
creating. Daniel's team pulled event records from the server's logs
and copied one suspicious registry value. Everything is in `files/`,
with a `MANIFEST.sha256` so you can check nothing changed on the way.

The records are real: they come from the staged intrusion you read
about in Chapter 5, on the book's test server, corvane-win01.

Daniel wants to know three things:

1. Which local account was created and made an administrator?
2. Which registry value would start the attacker's program again
   at the next sign-in? Give the value's name.
3. Which host name does that program contact? Decode it yourself:
   the answer must come from the registry value, not from the
   network log.

## The flag

    CORVANE{account_valuename_hostname}

Use lowercase, and keep any hyphens and dots in the names. For
example, `CORVANE{backup_updater_example.com}` has the right shape
but is wrong. Check it from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 05 'CORVANE{...}'
```

## Then write it up

Fill in the event-investigation worksheet from the chapter's
Practical Lab, one row per event in `timeline-utc.txt`. Then answer
the question Daniel will ask first: what should Marta do on that
server today, and what should she check on every other server?

## Rules

- Copy `files/` into Kali and work there.
- The network log names a real Microsoft address. Don't connect to
  it, scan it, or try the decoded command. You only need to read.
