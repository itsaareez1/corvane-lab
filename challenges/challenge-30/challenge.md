# Range Challenge 30: The Lock Leif Built

Frostline has cold lockers at petrol stations, for parcels with fish.
Leif wrote the app for the couriers: type the locker's six digits, and
the app shows what's written inside the door. "The code isn't in the
app," says Leif, "only its hash. And after three wrong tries it stops."

`cold-locker.apk` is the app. You don't have the code.

**Your task:** find what's written inside the door.

**Flag:** exactly as written there, `CORVANE{...}`. One text in the
package looks like a flag and isn't.

    python3 tools/check_flag.py 30 'CORVANE{...}'

You need `jadx` and a little Python. A phone isn't necessary, but the
chapter's virtual one will confirm your code.

Then write Leif two sentences: where the check belongs, and what the app
should hold.
