# Range Challenge 20: Twelve Handlers

**Briefing.** Corvane's drivers' app has an API of its own, written by
a different team: drivers see their jobs, update their status and
upload photos, and dispatchers manage drivers. Before it gets the same
treatment as the Partner API, Priya has pulled out twelve of its route
handlers. Each is a short Python function that gets the caller's token
claims, the path, the query string and the body. Some are fine. Her
question: "Which of these would let a driver, or anyone else, do or
see something they shouldn't?"

**You have:**

- `handlers.py`: the twelve handlers, `e01` to `e12`, and the helpers
  they share. Each one's docstring says what it's meant to do, and who
  for.
- `testbed.py`: calls any one handler as a driver, a dispatcher or
  nobody, with made-up data, inside one Python process. Nothing is
  sent anywhere. Run it with no arguments to see who's who.
- `hints.md`: hints, if you get stuck. Read one at a time.

**Your task:**

1. Read each handler and decide whether it's exploitable *as
   written*: can a caller get or change something its docstring
   doesn't allow them? e09 checks the tokens whose claims every other
   handler trusts, so a flaw there counts as a flaw of its own.
2. The flag is the IDs of the exploitable handlers, in order, joined
   by hyphens: `CORVANE{e98-e99}` (that example is wrong). Check it
   with `python3 tools/check_flag.py 20 'CORVANE{...}'`.
3. For each one you'd send back, write the OWASP API Top 10 category,
   the one-line reason and the fix. For each one you'd pass, write one
   line on why.

You can decide every handler by reading. Use the test bed to check an
idea: for example, `python3 testbed.py e02 d101 id=J-5002` asks for
driver d102's job as driver d101.
