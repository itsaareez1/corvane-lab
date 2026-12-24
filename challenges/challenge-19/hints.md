# Range Challenge 19: Hints

Read one hint at a time.

1. Six of the twelve are exploitable.
2. For each URL function, ask three questions from section 19.9: what
   does it check (text or addresses)? Does it connect to what it
   checked? Does it follow redirects? `urllib.request.urlopen()`
   follows them; `_get()` doesn't.
3. f03: what does `urlparse()` call the host in
   `https://name@other-host/`? Try it in Python.
4. f04: look at the blocked list, then at what `getaddrinfo()` can
   return for `[::ffff:10.20.0.5]`.
5. f07: checking every address isn't enough if the fetch looks the
   name up again, or goes somewhere else.
6. f08 and f10: what does `os.path.join()` do with an absolute path?
   And does `/tmp/x/cv-old` start with `/tmp/x/cv`?
7. f12: Chapter 19 mentions `str.format()` in section 19.5.
