# Range Challenge 28: Still Inside

Frostline, the cold store, had a leaked access key. Somebody used it on
the night of Tuesday 20 April 2027. On Wednesday morning Leif, who runs
Frostline's IT, deleted the key, stopped a strange machine and wrote
"incident closed". `trail.json` is the account's log of both days, in
CloudTrail's format. Times are UTC. The office uses 203.0.113.150, the
cold store 203.0.113.151.

**Your task:** find every way back in that the intruder made and that
nobody has removed.

**Flag:** the names of what's left (user, role or function), in the
order in which the intruder made or changed them, joined by hyphens,
for example `CORVANE{thisuser-thatrole}` (that example is wrong).

    python3 tools/check_flag.py 28 'CORVANE{...}'

Then write to Leif: four sentences, what to do first and why.
