# Range Challenge 23: The Warehouse Firewall

Warehouse 1's firewall, `fw-wh1`, sits between the warehouse office
network and its scanners, conveyors and printers. Its rules have
grown for five years. Sam wants them cut back to the warehouse's own
policy (`policy-wh1.md`) before the OT test in Chapter 34.

Marta has exported the rule set as JSON: `fw-wh1.json`. Twelve rules
have comments starting `r01` to `r12`.

**Your task:** find every rule that allows something the policy
doesn't. A rule that drops traffic doesn't allow anything. A rule
that only repeats what another rule already allows isn't a
violation either.

**Flag:** the comment IDs of those rules, in order, joined by
hyphens, for example `CORVANE{r98-r99}` (that example is wrong).

    python3 tools/check_flag.py 23 'CORVANE{...}'

`fwreview.py`, from your Chapter 23 folder, will help you read the
export, but it doesn't know the policy. It flags rules that are fine,
and misses some that aren't.

For each rule you flag, write one line: what it allows that the
policy doesn't, and the narrowest rule that would do the job instead,
if any is needed.
