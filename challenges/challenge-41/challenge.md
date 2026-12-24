# Range Challenge 41: Twelve Times Yes

Liv Tangen at Halden Freight has a customer with a questionnaire. In
May 2027, before anybody had tested anything, Stian Berge answered its
twelve questions with *yes*. Liv has now read the report of July's
test week. She wants to know which answers the test showed to be
wrong on the day they were given.

- `questionnaire.tsv`: the twelve questions and answers.
- `findings.tsv`: the eight findings, one line each.

1. Which answers does a finding contradict? The flag is `CORVANE{...}`
   with their numbers in order, lower case, joined by underscores, as
   in `q01_q02`.
2. One answer is true and still no comfort. Which, and why?
3. For which answers does the test week give no evidence either way?
   What would you tell Liv about those?
4. Stian didn't lie. Say in two sentences how an honest person comes
   to tick twelve boxes that are partly wrong.

Check: `python3 tools/check_flag.py 41 'CORVANE{...}'`
