# Range Challenge 40: The Second Opinion

Leif, of the fish shop Frostline, paid your invoice in the end. Now he
has a new problem. Before he called you, he had bought a
"security report" from a firm he found on the internet, for a third
of your price. It has twelve findings, two of them marked in red as
critical, and Leif's nephew has spent a week on the red ones.

"Before he spends another week," says Leif, "tell me which of these
I can believe."

You can't judge the findings themselves: you have no evidence and no
steps, which is a finding about the report in its own right. But each
finding comes with a rating, a score and a vector, and those three
either fit each other or they don't.

- `report.yaml` holds the twelve findings, R01 to R12, as delivered.
- `cvss31.py` from Chapter 40 gives the score of a vector.

Five of the twelve have a rating, score or vector that doesn't hold
up. Several others look odd and are in order.

Questions:

1. Which five, and what is wrong with each?
2. Two of the five are rated too high and two too low. Which mistake
   costs Leif more, and why?
3. Name three things that every finding in this report lacks.
4. What do you tell Leif about the two red ones?

The flag is the numbers of the five findings in order, in the form
`CORVANE{r01_r02_r03_r04_r05}`. Check it with:

    python3 ../../tools/check_flag.py 40 'CORVANE{...}'
