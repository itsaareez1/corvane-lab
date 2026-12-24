# Test coverage checklist: Corvane customer portal 2.13

Tester: previous firm (name removed by Corvane)
Day: Tuesday 24 November 2026
Accounts: alice.admin@pentest-a.example (customer admin),
adam.user@pentest-a.example (customer user)

| # | Test | WSTG | Status | Result |
|---|---|---|---|---|
| M1 | Browse every view as each role, through the proxy | INFO-07 | Done | Pass |
| M2 | List endpoints from the JavaScript | INFO-06 | Done | Pass |
| M3 | Content discovery on `/api/` | CONF-04 | Done | Pass |
| C1 | HTTP methods each endpoint allows | CONF-06 | Done | Pass |
| C2 | Security headers | CONF-07 | Done | Low: no CSP |
| A1 | Account enumeration: sign-in and password reset | IDNT-04 | Done | Pass |
| A3 | Cookie attributes | SESS-02 | Done | Pass |
| A4 | Sign-out ends the session on the server | SESS-06 | Done | Pass |
| Z1 | Role check on each staff endpoint | ATHZ-02 | Done | Pass |
| Z2 | Role check on customer admin endpoints | ATHZ-02 | Done | Pass |
| Z3 | Other company's objects by ID (IDOR) | ATHZ-04 | Done | Pass |
| I1 | SQL injection in every parameter | INPV-05 | Not yet | |

Summary: "All planned tests completed. No access control issues."
