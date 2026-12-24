# Range Challenge 19: Twelve Fetches

**Briefing.** Corvane's smaller Python services fetch URLs and open
files too: the drivers' app's delivery photos and text messages, the
careers site's CV import, the intranet's link previews and the label
printer service's documents. Priya has pulled out twelve short
functions, each of which takes a URL, a file name or a piece of text
from a request. Some are fine. Her question: "Which of these would let
someone outside reach something they shouldn't?"

**You have:**

- `functions.py`: the twelve functions, `f01` to `f12`, and the
  helpers they share.
- `testbed.py`: runs any one function against a pretend network and a
  scratch folder, inside one Python process. Nothing is sent anywhere.
  Run it with no arguments to see the pretend network.
- `hints.md`: hints, if you get stuck. Read one at a time.

**Your task:**

1. Read each function and decide whether it's exploitable *as
   written*: can a request make it fetch an internal address, read a
   file outside its folder, or show something it shouldn't?
2. The flag is the IDs of the exploitable functions, in order, joined
   by hyphens: `CORVANE{f98-f99}` (that example is wrong). Check it
   with `python3 tools/check_flag.py 19 'CORVANE{...}'`.
3. For each one you'd send back, write the one-line reason and the
   fix. For each one you'd pass, write one line on why, and whether
   you'd still change it.

You can decide every function by reading. Use the test bed to check
an idea, never anything that sends requests to systems you don't own.
