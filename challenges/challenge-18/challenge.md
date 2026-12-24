# Range Challenge 18: Twelve Ways into a Page

**Briefing.** Corvane has three smaller web applications besides the
portal: the drivers' app, the careers site and the staff intranet.
After today's findings, Priya wants to know whether the same mistakes
are in those. She's pulled out twelve short functions, each of which
puts a value from the URL into a page. Some are fine. Her question:
"Which of these would run someone else's script?"

**You have:**

- `snippets.js`: the twelve functions, `s01` to `s12`, and the two
  encoders they use. Each gets an element, `el`, and a value, `v`.
- `harness.html`: a page that runs one function with a value from the
  URL, for example `harness.html#s02=hello`.
- `hints.md`: hints, if you get stuck. Read one at a time.

**Your task:**

1. Read each function and decide whether it's injectable *as
   written*: can a value make the browser run script, either at once
   or when the user clicks something the function made?
2. The flag is the IDs of the injectable functions, in order, joined
   by hyphens: `CORVANE{s98-s99}` (that example is wrong). Check it
   with `python3 tools/check_flag.py 18 'CORVANE{...}'`.
3. For each one you'd send back, write a one-line fix. For each one
   you'd pass, write one line on why.

You can decide by reading alone. If you want to test an idea, open
`harness.html` in Kali's Firefox, or with Chapter 18's `victim.py`
and a `file:///` URL, with `alert(1)` as the only payload. Never
against a system you don't own.
