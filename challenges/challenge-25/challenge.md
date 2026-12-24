# Range Challenge 25: The Cold Store

Corvane's board likes the idea of buying Frostline, a cold-store
operator with one small domain, `frostline.example`. Before anybody
connects anything, Helen wants to know who really runs that domain.

Frostline's administrator has sent an export: `frostline-export.txt`.
It lists the accounts and their groups, the computers, the policies,
and every permission that isn't one of Windows' defaults.

**Your task:** `cato` is the only member of Domain Admins. Which of
the other accounts have a chain that works, and ends at control of
the domain or of a domain controller?

**Flag:** their names in alphabetical order, joined by hyphens, for
example `CORVANE{abel-bella}` (that example is wrong).

    python3 tools/check_flag.py 25 'CORVANE{...}'

For each account you name, write its chain, one step per line, and
the one change that breaks it. For each one you leave out, say where
its chain stops.
