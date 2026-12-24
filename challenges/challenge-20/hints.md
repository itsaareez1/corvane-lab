# Range Challenge 20: Hints

Read one hint at a time.

1. Six of the twelve are exploitable.
2. For every handler, ask the three questions from section 20.6:
   functions (may this caller use this route at all?), objects (is
   this one theirs?) and properties (may they read or write this
   field?). Then compare the answer with the docstring, not with what
   the app's screens show.
3. e02 and e06 both look a job up and then check something about it.
   Do they check the same thing?
4. e03 and e04 both take a body and call `update()`. What decides
   which fields can be written?
5. e07: who does the docstring say may reset a PIN, and where in the
   code is that checked? What comes back in the answer?
6. e09: what decides which way a signature is checked? Try
   `python3 testbed.py token disp7 none`, then give e09 the result.
7. e10: how many wrong postcodes does the docstring allow, and how
   many does one request check? When is a failure recorded?
8. e11: compare the docstring's three fields with the answer.
9. e12 answers every request the same way. That's the point of it.
