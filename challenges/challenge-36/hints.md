# Hints for Range Challenge 36

**Hint 1.** Take away every line of `logins.txt` that `normal.txt`
explains. Then take away every login that has a partner in the red
team's log: same account, same address, same server, and a time within
two minutes. What's left?

**Hint 2.** Look at the key's fingerprint in the line that's left, and
at the red team's logins to the same server. Then read the last two
lines of their log again. What did the cleanup remove, and what didn't
it remove?

**Hint 3.** The upload's address ends in `id=` and a long row of
digits and letters from `a` to `f`. Two of them make one character:
`bytes.fromhex(...)`.
