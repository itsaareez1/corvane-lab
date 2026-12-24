# Range Challenge 22: Hints

Read one at a time.

1. A `${{ }}` expression isn't a shell variable. The server replaces it
   with its value, as text, before the shell reads the script. So ask
   of each one: who chose that text, and could it contain `$(...)` or
   a quote?

2. Git allows a surprising amount in a branch name: `$`, `(`, `)`,
   `|`, `;` and `{` are all fine. Spaces aren't, but the shell's
   `${IFS}` stands in for one.

3. Moving a value into `env:` and using `"$VAR"` in the script is the
   fix for script injection, because the shell treats a variable's
   value as data. But a value that's put into a *second* shell, with
   `sh -c` or `eval`, is code again.

4. A job that runs the outsider's tests runs the outsider's code. What
   matters is whether that job holds the token, and that depends on
   the `if:` that guards it. Read each condition as an attacker would:
   what branch name makes it true?

5. Secret masking hides the exact value in the log, and on this
   server its base64 form too. It can't know every other way of
   writing the value: reversed, split, or spaced out.

6. Some of the twelve look alarming and are fine. A value the
   outsider can't choose (a run number, a commit's SHA) can't carry a
   payload, however it's used.
