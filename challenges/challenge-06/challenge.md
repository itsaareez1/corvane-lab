# Range Challenge 6: Removed Before Publishing

**Chapter:** 6, Programming and Scripting for Security Professionals
**Difficulty:** Starter
**Needs:** The lab running. Git in Kali (added in Chapter 6).

## The brief

Priya Nandakumar, Corvane's lead developer, wanted to share some
scripts with the operations team, so she published her Git repository on
the customer portal server:

    http://10.10.20.15/dev/ops-tools.git

She says it's fine: "There used to be an API key in there, but I
took it out months ago. Check `config.py` yourself."

Daniel wants to know whether the key is really gone. The key itself
is the flag.

## The flag

The key has the form `CORVANE{...}`. Check it from the
`corvane-lab` folder:

```bash
python3 tools/check_flag.py 06 'CORVANE{...}'
```

## Rules

- Work from Kali. Everything you need is on web01 over HTTP.
- Don't read the lab's build files (`lab/web01/`). The flag is in
  them, encoded, and reading them teaches you nothing.

## After you solve it

1. Write the finding as you would in a report: what you found, how,
   and why "we deleted it" isn't a fix.
2. List the two things Corvane must do now, in order. (Hint: one of
   them happens outside Git entirely.)
3. Bonus: write a short script that checks every commit in any
   repository for strings that look like keys, and run it against
   your own `corvane-inv` repository too.
