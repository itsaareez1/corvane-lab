# Range Challenge 31: The Crash Drawer

`coldlog` prints a report from the temperature recorders in Frostline's
trucks. Leif wrote it on a Friday. For two years he has kept every file
that crashed it: `crashes/c01` to `crashes/c12`.

**Your task:** how many different bugs are there, and which files belong
to the same one? Files belong together if ONE repair stops all of them
from crashing.

Work in the bench, in `~/ch31/challenge-31`. `make` builds the program
with both sanitizers. Then:

    ./coldlog crashes/c01
    ./drawer.py ABCDEFGHIJKL

`drawer.py` explains how to write the groups down.

**Flag:** `CORVANE{...}`

    python3 tools/check_flag.py 31 'CORVANE{...}'

Then write Leif the five lines that he needs.
