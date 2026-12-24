# Test coverage checklist: Corvane customer portal (test copy)

Engagement: CORV-2027-01, phase 1, portal days (amendment 1)
Tester:
Day:            Accounts used:

Status: **Done** (tested, result recorded), **Part** (some roles or
endpoints only: say which), **Planned** (day it's scheduled),
**N/A** (say why), **Not yet**.
Result: **Pass**, **Finding F-n**, **Lead** (worth more time), or
**Blocked** (say by what).
Evidence: the file names in `evidence/`, for example
`2027-03-16_1412_export-customer-id.txt`.

## Mapping

| # | Test | WSTG | Target | Status | Result | Evidence |
|---|---|---|---|---|---|---|
| M1 | Browse every view as each role, through the proxy | INFO-07 | All views | | | |
| M2 | List endpoints from the JavaScript | INFO-06 | `app.*.js` | | | |
| M3 | Content discovery: root, `/api/`, `/api/admin/` | CONF-04, CONF-05 | Both hosts | | | |
| M4 | Parameter list: path, query, body, cookies, headers | INFO-06 | Every endpoint | | | |
| M5 | Fingerprint servers and frameworks | INFO-02, INFO-08 | Both hosts | | | |

## Configuration

| # | Test | WSTG | Target | Status | Result | Evidence |
|---|---|---|---|---|---|---|
| C1 | HTTP methods each endpoint allows | CONF-06 | Every endpoint | | | |
| C2 | Security headers: HSTS, CSP, framing, referrer | CONF-07, CONF-12 | `/`, `/api/` | | | |
| C3 | Error pages and messages | ERRH-01 | Unknown paths, bad input | | | |
| C4 | Passive scanner alerts triaged | | ZAP Alerts | | | |

## Identity, authentication and sessions

| # | Test | WSTG | Target | Status | Result | Evidence |
|---|---|---|---|---|---|---|
| A1 | Account enumeration: sign-in and password reset | IDNT-04 | `/api/login`, `/api/password-reset` | | | |
| A2 | Role definitions match the design note | IDNT-01 | All roles | | | |
| A3 | Cookie attributes | SESS-02 | `portal_session`, `admin_state` | | | |
| A4 | Sign-out ends the session on the server | SESS-06 | `/api/logout` | | | |
| A5 | Password reset tokens: length, lifetime, reuse | ATHN-09 | `/api/password-reset/confirm` | | | |
| A6 | MFA can't be skipped | ATHN-11 | `/api/login` | | | |

## Authorization (every endpoint, every role)

| # | Test | WSTG | Target | Status | Result | Evidence |
|---|---|---|---|---|---|---|
| Z1 | Role check on each staff endpoint | ATHZ-02 | `/api/admin/*` | | | |
| Z2 | Role check on customer admin endpoints | ATHZ-02 | `/api/company/users` | | | |
| Z3 | Other company's objects by ID (IDOR) | ATHZ-04 | Shipments, invoices, exports, users | | | |
| Z4 | Fields the client shouldn't set: `role`, `customer_id` | ATHZ-03 | `POST /api/company/users` | | | |

## Input handling

| # | Test | WSTG | Target | Status | Result | Evidence |
|---|---|---|---|---|---|---|
| I1 | SQL injection in every parameter | INPV-05 | All parameters | | | |
| I2 | Stored script in carrier notes | INPV-02 | `note` field | | | |
| I3 | Reflected and DOM script | INPV-01, CLNT-01 | Search, hash routes | | | |

## Out of scope today, and why

-

## Leads for later days

-
