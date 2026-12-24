# Range Challenge 17: Hints

Read one hint at a time.

1. Six of the twelve are injectable.
2. A check that runs *before* the value is used only helps if it
   accepts nothing dangerous. Ask what each check lets through.
3. q03: SQLite, unlike MariaDB, has no backslash escapes. Inside a
   SQLite string, `''` is the only way to write a quote.
4. q05: "starts with ref" is true of `ref, (SELECT ...)`.
5. q07: the shell has more separators than `;` and `&`.
6. q09: `json.loads` can return more than strings.
7. q10: a wildcard is not the only character that matters in an LDAP
   filter.
