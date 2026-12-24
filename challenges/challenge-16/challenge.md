# Range Challenge 16: Token Audit

**Briefing.** The portal isn't the only Corvane application that signs
staff in through the identity provider. Corvane Timesheets does too,
and it was written by the same contractor, with its own hand-written
token check. Priya's colleague in IT has exported Timesheets' sign-in
log for the first two weeks of March 2027: twelve sign-ins, all of
them accepted. Priya wants to know how many should have been.

**You have:**

- `timesheets-signins-2027-03.csv`: one row per sign-in, with the
  time the token was presented (`presented_at`, UTC), the `nonce`
  Timesheets issued for that sign-in (`session_nonce`), what Timesheets
  did (`result`) and the ID token itself.
- `jwks.json`: the identity provider's published key set, as it was
  in March.
- Timesheets' registration with the identity provider:
  - issuer: `https://login.lab.test/7f3a2c1e-5b4d-4e8f-9a6b-1c2d3e4f5a6b/v2.0`
  - client ID: `b7e14a52-9c3d-4f61-8a2e-5d6c7b8a9f01`
  - signing algorithm: `RS256` only
  - allowed clock skew: 300 seconds either way

**Task.** Decide, for each token, whether a correct validator would
have accepted it at the time it was presented. Write down why for each
one you'd refuse.

**Flag.** The IDs of the tokens a correct validator refuses, in order,
joined by hyphens: `CORVANE{t98-t99}` (that example is wrong). Check
it from the `corvane-lab` folder with
`python3 tools/check_flag.py 16 'CORVANE{...}'`.

Then write Priya three or four sentences: which checks Timesheets'
validator is missing, and what she should ask the contractor to use
instead.

The tokens were made for this challenge with the lab's published key.
They are not real tokens, and the people in them are Corvane's
fictional staff.
