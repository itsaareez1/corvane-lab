# Range Challenge 39: The Invoice

Leif, of the fish shop Frostline, has learned from June. This time he
hired a professional, for three days, with a signed authorization. The
work is done, the report is fine, and Leif doesn't want to pay the
invoice. "My web shop was down on Tuesday from a quarter past one to
twenty-five to two, in the middle of the lunch orders, and my nephew
says the tester did things he wasn't allowed to."

The tester says every command was inside the authorization. You've been
asked to look at the papers.

- `authorization.txt` holds the scope, the exclusions, the windows,
  four rules, and one amendment.
- `commands.log` is the tester's own command log for the three days,
  forty lines, with times in UTC.

Four of the forty lines broke the authorization, each in a different
way. Several others look wrong and aren't.

Questions:

1. Which four lines, and which sentence of the authorization does each
   break?
2. Was the tester the cause of Tuesday's outage? What do the papers
   allow you to say, and what not?
3. Name two things in the authorization itself that made mistakes
   likely.
4. Should Leif pay?

The flag is `CORVANE{` followed by the numbers of the four lines in
rising order, two digits each, joined by underscores, and `}`. Check it
with `python3 tools/check_flag.py 39 'CORVANE{...}'`. Nothing here
touches a real system.
