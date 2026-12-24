# Range Challenge 43: Count What Answers

**Difficulty:** medium. **Time:** about 30 minutes.

It's Tuesday 4 April 2028, five days after the board meeting. The
board has asked for a first comparison of the asset inventory with a
scan, and Daniel Okafor has picked Warehouse 2 for it. Sindre Holm
did the visit on his own. It's his first.

He has come back with a folder and a worried face. His scan found
addresses that the inventory doesn't know, and he "had a quick look"
at each of them before he thought about whether he should.

## What you have

- `scope.txt`, `exclude.txt`, `contacts.md`: the engagement's papers
- `inventory.tsv`: Corvane's inventory for Warehouse 2
- `scan/up.txt`: what answered Sindre's scan
- `captures/`: what each unknown address showed him

## Your task

1. Find the addresses that answer and aren't in the inventory, and
   the address that is listed and doesn't answer.
2. For each unknown address, decide: is it a finding, is it ours, or
   is it something he should never have touched?
3. Each capture holds a flag, lightly disguised. Only one of them is
   the flag of this challenge: the one from the address that is a
   finding. Check it on your own computer, in the lab repository:
   `python3 tools/check_flag.py 43 'CORVANE{...}'`

4. Write Sindre four sentences: which address is the finding and
   why, what the other two are, what he has to tell Daniel today,
   and what he does differently next time.

## Rules

Work in the lab container. The tools of Chapters 39 and 43 are in
`~/ch39` and `~/ch43`. Everything in the folder is made up.
