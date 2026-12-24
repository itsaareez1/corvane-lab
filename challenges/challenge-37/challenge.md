# Range Challenge 37: Three Rules and a Night

Leif, of the fish shop Frostline, learned something from his red team's
Saturday. His administrator has set up a small log collector and
written three alarm rules. "Three. In a week. He's very proud."

On Saturday 19 June 2027 the administrator comes in and finds
twenty-one alarms since Friday noon. All of them are the same one: the
till, packing its hourly sales. He closes them. You're asked to have a
second look.

- `night.log` holds what the two servers wrote from Friday noon to
  Saturday morning.
- `rules.yaml` holds the three rules, each a regular expression, one
  with an exception.
- `alerts.txt` is what they raised.

Servers: `fl-shop01` (the web shop) and `fl-nas01` (storage). The till
is 10.30.5.30, Leif's PC is 10.30.1.20, the administrator's is
10.30.1.21.

## Questions

1. One of the three rules has never fired, and never will on these
   servers. Which one, and why? The answer is one word in the log lines.
2. With that rule repaired, what does the night look like? Which
   account, from which address, and when did it get in?
3. What did the visitor leave behind so that it can come back?
4. Write the rule that would have caught question 3, with one line that
   must fire and one ordinary line from this same log that must stay
   quiet. And say what you'd do about rule R1.

The flag is in the answer to question 3, `CORVANE{...}`, and it isn't
in plain sight.

    python3 tools/check_flag.py 37 'CORVANE{...}'

You don't need the lab for this one. A text editor, `grep` and a few
lines of Python are enough. There are hints in `hints.md`.
