# Hints for Range Challenge 10

Try each hint only after you've been stuck for 15 minutes.

1. The carrier says the key was on Corvane's public code site.
   Start with the list of Corvane's own repositories on
   `code.osint.test`, and remember that a file removed later is still
   in the repository's history.

2. Clone the likeliest repository and run a secret scanner over its
   whole history, as in section 10.8. The scanner tells you the file
   and the commit. `git show <commit>` tells you what else was in
   that file.

3. The file names a hostname. Ask passive DNS about it, exactly as
   you did for `promo.corvane.example`, and convert `time_last` to a
   date with jq's `todate`. If you want a second source, the
   hostname's certificates are in the CT logs too.
