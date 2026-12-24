# Penetration Test Engagement Plan

Template for Chapter 8's practical project. Replace every
`<...>` and delete guidance in *italics* before you send it.

## 1. Document control

| Field | Value |
|---|---|
| Engagement ID | `<CORV-2027-01>` |
| Client | `<Corvane Logistics Ltd>` |
| Version and date | `<0.1, draft>` |
| Prepared by | `<name, role>` |
| Reviewed by | `<name, role>` |
| Classification | Confidential: client and testing team only |

## 2. Background and objectives

*Two or three sentences on why the client wants this test now.
Then the objectives: what the client must be able to decide or
prove when the report arrives. Each objective should be testable.*

| # | Objective | How we'll show it's met |
|---|---|---|
| O1 | `<...>` | `<...>` |

## 3. Approach and methodology

*Name the methodology (PTES, NIST SP 800-115, OWASP WSTG) and say
which phases apply. Say the test type: black, gray or white box;
announced or unannounced; external, internal or both.*

## 4. Scope

### 4.1 In scope

| Asset | Address or URL | Owner (who authorizes) | Notes |
|---|---|---|---|
| `<...>` | `<...>` | `<...>` | `<...>` |

### 4.2 Out of scope

| Asset | Reason |
|---|---|
| `<...>` | `<...>` |

### 4.3 Accounts and access provided

*Test accounts, VPN access, source code, documentation. Who
creates them, and when they will be disabled.*

## 5. Rules of engagement

| Topic | Rule |
|---|---|
| Testing windows | `<days, hours and time zone>` |
| Permitted techniques | `<...>` |
| Prohibited techniques | `<denial of service, social engineering, ...>` |
| Rate limits | `<...>` |
| Exploitation | `<allowed? confirm before? stop at proof?>` |
| Data handling | `<what may be accessed, copied, kept; when deleted>` |
| Source addresses | `<tester IP addresses the client should expect>` |
| Critical findings | `<report immediately to ... within ... hours>` |
| Stop conditions | `<when testing stops and who may restart it>` |

## 6. Contacts and communication

| Role | Name | Phone | Email | Available |
|---|---|---|---|---|
| Client authorizer | | | | |
| Client technical contact | | | | |
| Client emergency contact (24/7) | | | | |
| Test lead | | | | |

*Status updates: how often, by what channel. Secure channel for
findings and credentials.*

## 7. Risks of the test itself

| # | What could go wrong | Likelihood | Impact | How we prevent it | What we do if it happens |
|---|---|---|---|---|---|
| R1 | `<...>` | | | | |

## 8. Evidence plan

*Where evidence is stored, how it's named, how commands are logged,
how integrity is shown (hashes), time zone and clock source, who
may access it, and when it will be destroyed.*

## 9. Schedule and deliverables

| Milestone | Date |
|---|---|
| Kickoff call | |
| Testing starts | |
| Testing ends | |
| Draft report | |
| Final report | |
| Retest window | |

## 10. Assumptions and dependencies

*What you need from the client, and what happens to the schedule
if you don't get it.*

## 11. Authorization

*The plan doesn't authorize anything by itself. It refers to the
signed authorization letter, which must name the scope above and be
signed by someone with authority over every in-scope asset.*

| Authorization letter reference | `<...>` |
|---|---|
| Signed by | `<name, title>` |
| Date | `<...>` |
