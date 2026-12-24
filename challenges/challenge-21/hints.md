# Range Challenge 21: Hints

Read one hint at a time.

1. Six of the twelve break their rule.
2. For each function, write the docstring's rule as an invariant,
   then look for the input, the order, or the timing that breaks it:
   the same request twice, several at once, a number nobody expected,
   or another company's ID.
3. Three functions call `db.slow()`. Which of them check something
   before the slow call and change it after?
4. r04 and r10 both take a number. What does each one check about
   it, and what does the docstring say it must be?
5. r05: what exactly does it refuse, and what does its docstring say
   it should refuse?
6. r07: what happens the second time you cancel the same order?
7. r11: what is it counting, and what does its docstring say it
   counts?
8. r12: whose orders can it copy, and at whose prices?
