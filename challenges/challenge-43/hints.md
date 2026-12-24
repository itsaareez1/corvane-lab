# Hints for Range Challenge 43

Read one hint, try again, and only then read the next.

1. `~/ch43/invdiff.py inventory.tsv scan/up.txt` does the comparison.
   Without a third argument it doesn't know which address is yours.
2. Two of the three unknown addresses are explained by the
   engagement's own papers: one by `contacts.md`, one by
   `exclude.txt`. `~/ch39/inscope.py` reads the second for you.
3. The disguise is base64. `jq -r .service_note FILE | base64 -d`
   reads it.
4. A flag that scolds you is not the flag you're looking for.
