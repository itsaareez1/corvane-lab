# Range Challenge 17: Twelve Queries

**Briefing.** Before the warehouse team's audit next month, they've
asked for a quick review of twelve functions from three internal
services: the label service, the gatehouse yard tools and the driver
directory. Every one takes text from outside, from a form, an API
request or a carrier's file, and uses it to build a query, a command,
a filter or a parse. Some are fine. Priya's question: "Which ones
would you send back?"

**You have:**

- `functions.py`: the twelve functions, `q01` to `q12`. The label
  service keeps its data in SQLite, not MariaDB.
- `hints.md`: hints, if you get stuck. Read one at a time.

**Your task:**

1. Read each function and decide whether it's injectable *as
   written*: can input change the structure of the query, command,
   filter or document, rather than only being a value in it?
2. The flag is the IDs of the injectable functions, in order, joined
   by hyphens: `CORVANE{q98-q99}` (that example is wrong). Check it
   with `python3 tools/check_flag.py 17 'CORVANE{...}'`.
3. For each one you'd send back, write a one-line fix. For each one
   you'd pass, write one line on why, and whether you'd still change
   it.

You don't need to run anything. If you want to try an idea, do it in
your own lab, never against a system you don't own.
