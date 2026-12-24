# Range Challenge 27: Nine Mails from Frostline

Frostline, the cold store from Chapter 25, wants to move its DMARC
policy from `none` to `reject` tomorrow. Before it does, its IT person
sends you nine mails that arrived at Corvane last Friday. All nine say
"Frostline" somewhere in the sender. The files are in `mails/`, with
the headers as Corvane's mail server wrote them. `senders.csv` lists
the systems that really send for Frostline.

**Your task:** find every mail for which tomorrow's policy would do the
wrong thing: a real one that would be refused, or a false one from
Frostline's own domain that would still get in.

**Flag:** the `X-Ref` words of those mails in the order of their file
numbers, joined by hyphens, for example `CORVANE{amber-heath}` (that
example is wrong).

    python3 tools/check_flag.py 27 'CORVANE{...}'

Then write three sentences for Frostline: what to fix before the
change, and which mail no DMARC policy of theirs will ever stop.
