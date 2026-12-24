# Range Challenge 7: The 2019 Archive

**Chapter:** 7, Cryptography Fundamentals for Security Testers
**Difficulty:** Starter
**Needs:** The lab running, with the Chapter 7 Kali image (John the
Ripper and OpenSSL)

## The brief

Corvane moved its carriers to `sftp01` in 2024, but the old carrier
site is still running on web01:

    https://10.10.20.15:8443/

Marta thinks nothing on it matters any more. Daniel isn't so sure:
during the TLS audit in Chapter 7 you'll see how old that site's
configuration is, and old sites keep old files.

Find out what the old site still holds, and whether its encrypted
archive really is protected. The proof Daniel wants is the flag
inside the archive.

## The flag

The flag has the form `CORVANE{...}`. Check it from the
`corvane-lab` folder:

```bash
python3 tools/check_flag.py 07 'CORVANE{...}'
```

## Rules

- Work from Kali, over the network. Don't use `docker exec` on web01.
- Use the wordlist that comes with John the Ripper
  (`/usr/share/john/password.lst`). You don't need anything bigger.
- Don't read the lab's build files (`lab/web01/`). The flag is in
  them, encoded, and reading them teaches you nothing.

## After you solve it

Write the finding as you would in a report. It should cover at least
three separate problems, and say which one you'd fix first and why.
