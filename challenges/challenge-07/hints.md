# Hints for Range Challenge 7

Try each hint only after you've been stuck for 15 minutes.

1. The site's home page doesn't link anywhere, but old sites often
   have folders that list their own contents. Chapter 7's TLS
   section shows how to fetch pages from this site with `curl`, even
   though its certificate is expired. Try the obvious name for a
   folder full of old exports.

2. The README tells you what the archive's password is: someone's
   account password. You have that account's password hash. What
   kind of hash is 32 hexadecimal characters long, and how fast can
   John the Ripper try guesses against it?

3. Put the hash in a file as `username:hash`, and run John with
   `--format=Raw-MD5` and the wordlist. Then decrypt the archive with
   the same `openssl enc` options the README names, adding `-d`.
