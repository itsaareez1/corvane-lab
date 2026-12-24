# Range Challenge 42: Deleted Is Not Gone

**Difficulty:** easy to medium. **Time:** about 30 minutes.

Rakel Nygaard, a tester you know from a meetup, wants to make her
notes repository public tomorrow. It's her first portfolio. She has
sent you a copy as a Git bundle and one question: *is there anything
in here that I shouldn't publish?*

She has looked at every file herself, and the files are fine.

## Your task

1. Unpack the bundle: `git clone portfolio.bundle repo`.
2. Find everything that would become public with the repository and
   shouldn't. There are two such things. Neither is in the files you
   see after the clone.
3. One of them holds a flag, lightly disguised. Check it on your own
   computer, in the lab repository:
   `python3 tools/check_flag.py 42 'CORVANE{...}'`

4. Write Rakel three sentences: what you found, why deleting a file
   didn't remove it, and what she has to do before tomorrow.

## Rules

Work in the lab container, which has no network. Everything in the
bundle is made up for this challenge.
