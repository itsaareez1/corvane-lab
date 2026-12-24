# Hints for Range Challenge 14

Try each hint only after you've been stuck for 15 minutes.

1. Read Figure 14-6 again. Which entry in `X-Forwarded-For` did a
   proxy Corvane controls add, and which entries could the client
   have written itself?

2. Corvane runs exactly one proxy in front of the portal, so exactly
   one entry is trustworthy: count from the right.

3. Python's `csv` module reads the quoted `ip` field correctly.
   `ip.split(",")[0].strip()` is Priya's address; what's yours?

4. One sign-in came from the office but starts with `127.0.0.1`.
   What would put that address in the header, and would Priya's check
   allow it?
