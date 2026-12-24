# Range Challenge 10: The Carrier's Key

**Chapter:** 10, Open-Source Intelligence
**Difficulty:** Starter
**Needs:** Kali and the training internet from Chapter 10. Use only
the training internet's services (`*.osint.test`, `dns.osint.test`
and `www.corvane.example`). Nothing in the DMZ is touched.

## The brief

On Friday Daniel forwarded you an email from one of Corvane's
carriers:

> Hello. While setting up our integration last year, one of our
> developers noticed that a Corvane developer had once published one
> of our API keys on your public code site. It was removed quickly,
> but we thought you should know. We never heard anything back.

Daniel wants to know three things before he decides what to do:

1. Which carrier's API key was published?
2. In which commit was it published? (Give the short, 7-character
   commit hash.)
3. The key was set up to call a particular hostname. According to
   passive DNS, on what date was that hostname last seen resolving?

## The flag

    CORVANE{carrier_commit_date}

Write the carrier in lowercase as it appears in the file, the commit
as its 7-character short hash, and the date as YYYY-MM-DD. For
example, `CORVANE{velox_1a2b3c4_2024-01-31}` (that one's wrong).
Check it from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 10 'CORVANE{...}'
```

## Then write it up

Write Daniel a short note, five sentences or fewer: what was
exposed, for how long it was public, whether the hostname still
exists, and why the key might still matter even if it doesn't. End
with what you recommend he does next.

## Rules

- Passive and semi-passive work only, against the training internet.
- Don't try the key against anything, in the lab or anywhere else.
  Finding a credential doesn't give you permission to use it.
- Record what you find the way Chapter 10 recommends: the source,
  the date, and the exact command.
