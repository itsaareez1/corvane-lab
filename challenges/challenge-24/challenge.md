# Range Challenge 24: The Packing Server

`pack01` runs nine small services for the packing line, each
installed by whoever needed it that week. A temporary worker's
account, `wh-temp`, can log in to it.

Marta has exported everything you need: `pack01-export.txt`. It lists
the account's groups and, for each service, the account it runs as,
how it starts, its path, its own access list, the permissions of its
program and folders, and who may change its registry key.

**Your task:** you can't touch the server. Which services would let
`wh-temp` become SYSTEM, at the latest when the server next restarts?

**Flag:** the names of those services in alphabetical order, joined
by hyphens, for example `CORVANE{PackAbc-PackXyz}` (that example is
wrong).

    python3 tools/check_flag.py 24 'CORVANE{...}'

Section 24.6 explains the letters in a service's access list. For
each service you name, write one line: what `wh-temp` would change,
and the fix. For each one you leave out, say what looked wrong and
why it isn't enough.
