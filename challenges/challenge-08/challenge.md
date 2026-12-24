# Range Challenge 8: The Disputed Outage

**Chapter:** 8, Penetration Testing Methodologies and Engagement
Planning
**Difficulty:** Starter
**Needs:** Kali (any recent image). No lab targets: this challenge
is analysis only.

## The brief

Before hiring your firm, Corvane let a freelance tester run a quick
one-day check of the DMZ on 18 December 2026. That afternoon, the
carrier Nordfrakt couldn't upload its manifests to sftp01. The
freelancer says it wasn't them.

Daniel has sent you everything he has, in `files/`:

- `rules-of-engagement.txt`: what the freelancer agreed to
- `emails.txt`: Nordfrakt's complaint and the freelancer's reply
- `logs/` and `MANIFEST.sha256`: the freelancer's command logs and
  the manifest they made at the end of the day
- `sftp01-auth.log`: sftp01's own authentication log for the
  afternoon

Daniel wants to know four things:

1. Which tool caused Nordfrakt's failures?
2. Against which server (give its lab name)?
3. Was it run inside or outside the agreed window for that server?
4. Are the freelancer's logs intact, or has one been altered?

## The flag

The flag is built from your four answers:

    CORVANE{tool_server_inside-or-outside_intact-or-altered}

For example, `CORVANE{nmap_web01_inside_intact}` (that one's
wrong). Use lowercase, and the words `inside` or `outside`, and
`intact` or `altered`. Check it from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 08 'CORVANE{...}'
```

## Then write it up

A flag only proves you got the answer. Write Daniel a short note
(half a page) that a non-technical reader could follow: what
happened, when (in Port Halden time), the evidence for each point,
and what you'd put in your own engagement plan so it can't happen
on your test.

## Rules

- Copy `files/` into Kali and work there.
- Don't run anything against the lab for this challenge.
