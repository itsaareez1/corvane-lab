# Range Challenge 21: The Returns Desk

**Briefing.** The shop is getting returns and refunds, written by the
same agency, and not yet released. Priya has pulled out twelve of its
functions: returns, refunds to card and to credit, gift cards, credit
passed between colleagues, discount codes, re-ordering, and photos of
damaged goods. Each one's docstring states the rule it keeps. Her
question: "Which of these break their own rule, given a customer who
tries?"

**You have:**

- `returns.py`: the twelve functions, `r01` to `r12`, and the helpers
  they share. Each one's docstring is the rule.
- `testbed.py`: calls any one function as a user of Company A or
  Company B, or as nobody, with made-up data, inside one Python
  process. Nothing is sent anywhere. It can call a function several
  times one after another, or several times at once (`-x N`), and
  prints what happened to balances, wallets and card refunds. Run it
  with no arguments to see who's who.
- `hints.md`: hints, if you get stuck. Read one at a time.

**Your task:**

1. Read each function and decide whether a customer (any signed-in
   user, or anyone for the public one) can make it break the rule in
   its docstring, *as written*. A function that keeps its rule but
   that you'd write differently still holds.
2. The flag is the IDs of the functions that break their rule, in
   order, joined by hyphens: `CORVANE{r98-r99}` (that example is
   wrong). Check it with `python3 tools/check_flag.py 21
   'CORVANE{...}'`.
3. For each one you'd send back, write the rule it breaks, the abuse
   case (as a customer, I ..., so that ...), and the fix. For each one
   that holds, write one line on why.

You can decide most of them by reading. Use the test bed to check an
idea: for example, `python3 testbed.py -x 5 r09 ben '{"return":
"R-0002"}'` asks for the same refund five times at once.
