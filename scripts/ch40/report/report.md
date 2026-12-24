# {{ meta.client }}

## {{ meta.title }}

| | |
|---|---|
| Engagement | {{ meta.engagement }} |
| Version | {{ meta.version }}, {{ meta.date }} |
| Status of findings | as on {{ "16 July 2027" }} |
| Prepared by | {{ meta.firm }}: {{ meta.lead }}; {{ meta.reviewer }} |
| Classification | {{ meta.class }} |

**Who has this document.** Helen Achterberg (sponsor), Daniel Okafor,
and the owners of findings: Marta Lindqvist, Priya Nandakumar, Sam
Whitlow, Amir Rahimi, Noor Aziz and Ingrid Solheim. The board
receives section 1 only. Our copy is destroyed on the agreed date.

**Versions.** 0.1, 23 July: draft to Daniel Okafor. 0.2, 27 July:
after the read-through with the owners; 9 corrections of fact, 11
owners changed, no rating changed. 1.0, 30 July: this version.

**How to read it.** Section 1 is for the board and stands alone.
Sections 2 to 6 are for the people who run security at Corvane.
Section 7 and the appendices are for the people who fix things.

---

## 1. Summary for the Board

{% include "summary.md" %}
---

## 2. What We Tested, and What We Didn't

| When | What | How |
|---|---|---|
| 1 to 5 February; retest 1 March | The servers that face the internet (DMZ) | Discovery, scans with two scanners, every result checked by hand |
| 15 to 25 March | Customer portal, Partner API, the shop, and how the software is built | By hand, against a test copy with two test companies; source code from the third day |
| 12 to 29 April | Internal network, servers, Active Directory, wireless, e-mail and service desk, cloud accounts, Kubernetes, drivers' app | Configuration reviews with read-only accounts; tests from an office socket; six test calls |
| 10 to 27 May | Gate programs, weighing box, belt gateway, the assistant Cora | On a bench and a training belt; Cora on its test copy |
| 1 to 8 June | Detection and response | Planning of exercise Copper Gull, a day on the monitoring rules, and the examination after the incident of 4 June |

Each part had its own written authorization, signed by Helen
Achterberg, and its own rules. They are in the engagement folder.

**What this report can't tell you.** A test finds what a few people
could find in the days they had. It doesn't prove that nothing else
is there. And these limits apply:

- The portal, the Partner API and the shop were tested on a copy.
  Production was not attacked. Where a fix was retested, that was on
  the copy too, unless the finding says otherwise.
- Belts and controllers in the warehouses were never sent anything.
  The findings about them come from a bench, a training belt and one
  receiver of our own. Only Warehouse 1 was visited; five of six
  belts were not looked at.
- Microsoft 365 and the real sign-in service were reviewed from
  exports and not tested.
- No test of load, and none that could have stopped a service.
- Nordlast, bought in January, was looked at only through its
  directory and one cloud project.
- Exercise Copper Gull (2 June) has its own report to Daniel Okafor.
  Its results are not used here.
- A status of *fixed* is Corvane's statement. Only *retested* means
  that we have seen it.

## 3. The Results in Numbers

**By area and rating.**

{{ table("area") }}

**By status on 16 July.** *Retested*: we checked the fix. *Fixed*:
Corvane reports it; we check in September. *Partly*: one half done.

{{ table("status") }}

**What is not closed, by area.**

{{ table("area", not_closed) }}

**Whose systems.** Findings in systems that a supplier built,
installed or runs, against Corvane's own.

{{ table("supplier") }}

## 4. Six Risks to the Business

The findings matter because of what they add up to. We grouped the
ones that lie on the same road into six risks, and rated each on
Corvane's own scale (Appendix B) twice: as it stood when we found
it, and as it stands now. The ratings are our judgment. The last
column is counted from the register.

{{ risks() }}

**R1. Ransomware stops the warehouses.** In January there were at
least three ways in (the supplier's connection, a telephone call to
the service desk, forged mail), a directory in which any account
could become an administrator, and backups that the same intruder
could delete. Nearly all of that is closed. What remains: the
supplier's connection still uses the settings of 2023 (F74); a
restore of the dispatch files has never been timed (F196); and
nobody may, in writing, disconnect a warehouse (F195). The impact
stays at the highest level until a restore has been proved.

**R2. Customers' data read by others.** Every finding on this road
is closed. The rating is not *low*, because one of them had been
open to the internet for 173 days without a record of who read it.

**R3. Money or goods given away.** Closed. The shop's three flaws
were each proved once and fixed within a day.

**R4. A belt stops or runs wrong.** The office network no longer
reaches the belts, and the date fault in the weighing box was
replaced before 1 June. The belt gateways are the open part: their
maker's new firmware solves two problems of five (F165 to F174).

**R5. A supplier's fault becomes ours.** The least improved. Single
faults were fixed, but the cause was not: nobody checks a supplier's
work before it goes live, and the contracts don't ask for it (F207).

**R6. An attack isn't noticed in time.** In January, no. On 4 June,
within minutes. The servers are now watched; the portal, the wireless
networks and reported e-mails are not yet (F43, F117, F122).

## 5. Ten Causes

One finding is a fault. Thirty with the same cause are a habit, and
a habit is fixed once, at its source. We gave each finding one cause.

{{ table("cause") }}

**The same, for what is not closed.**

{{ table("cause", not_closed) }}

What each cause asks for:

| Cause | One change at the source |
|---|---|
| Networks and settings left open | Check every new server against its build standard before go-live, and keep the result |
| Passwords and keys that others can get | A password manager and a secrets service; no shared passwords; a search for secrets in every repository |
| Software trusts what it is sent | Review of each new feature's inputs before it is built; tests for misuse in the pipeline |
| Software doesn't check who is asking | One place in the code that decides access, and a test for each role and each company |
| No rule, no owner, or a rule on paper only | An owner and a review date for every system and every standard |
| Nobody would have noticed | A test for every alarm, and a check that each source is understood, not only received |
| More rights than the job needs | Administrator rights for hours, on request; a yearly review of who has what |
| Temporary things that stayed | An end date on every exception, rule and test account, and a monthly list of those past it |
| A supplier's work that nobody checked | A security check before acceptance, and security clauses in every contract |
| Old software and missed updates | Automatic updates where possible; a list of what can't be updated, with an owner |

## 6. Plan

The order below is ours; the dates are Corvane's to set. Corvane's
Remediation Policy 1.0 gives 14 days for critical findings, 30 for
high, 90 for medium and 180 for low.

**First: the {{ n.late_high }} high findings past their date.** Each
needs a date and a name this month, or a signed acceptance.

{{ late_list() }}

**By the retest in September.** The decisions of section 1; the
first timed restore (F196); alarms for the portal (F43); the
remaining {{ n.late - n.late_high }} medium findings past their date.

**By the next yearly test, February 2028.** The changes at the
source from section 5. They cost more than single fixes and save
more: of {{ n.all }} findings, {{ n.all - n.supplier }} were in
Corvane's own systems, and most of those trace back to a missing
check before go-live.

## 7. Findings in Detail

Every finding has a page in this form. [In this sample, six are
printed. The other {{ n.all - 6 }} are in Appendix A by title.]

{{ written() }}

## 8. The Retest

In September we check every fix that we haven't seen:
{{ n.to_retest }} findings that are reported as fixed or are partly
fixed. Open findings are not retested, because there is nothing to
check. After the retest Corvane receives a letter with one line per
finding: closed, still open, or changed.

---

## Appendix A. Register of All Findings

Status on 16 July 2027. Titles are shortened; an ellipsis marks a cut.

{{ register() }}

## Appendix B. How We Rate

**Rating of a finding.** *Critical*: alone, it gives control of a
central system or exposes many customers' data, with little skill.
*High*: serious harm, but it needs a condition such as an account,
a place on the network, or a second flaw. *Medium*: it helps an
attacker or weakens a protection. *Low*: little use alone; fix with
normal maintenance. Where a flaw can be scored, we give the CVSS 3.1
base score and its vector. Where our rating differs from the
score's band, the finding says why.

**Corvane's risk scale.** Likelihood within a year: 1 unlikely
(needs skill, luck and inside knowledge), 2 possible (a capable
attacker with time), 3 likely (known method, tools exist, it has
happened to similar firms), 4 expected (no skill needed, or already
happening). Impact: 1 minor (handled inside a team), 2 moderate (one
customer affected, or a service down under four hours), 3 major (a
warehouse stopped for a shift, several customers' data, a notice to
the authority), 4 severe (all warehouses stopped for more than a
day, or a large customer lost). Risk is likelihood times impact: up
to 3 low, 4 to 6 medium, 8 or 9 high, 12 and more very high.

## Appendix C. Method

We followed the Penetration Testing Execution Standard for the
course of each test, the OWASP Web Security Testing Guide 4.2 and
the OWASP API Security Top 10 of 2023 for the portal, the OWASP
MASVS for the drivers' app, and NIST SP 800-115 for technical
testing in general. Corvane's own standards (network, server build,
directory, wireless, e-mail, cloud, containers) were the measure for
the configuration reviews. Tools and versions are listed in the day
notes of each test.

## Appendix D. Evidence

The evidence for the findings in section 7 is delivered with this
report. Each file can be checked against its fingerprint (SHA-256):

```
{{ manifest }}
```

Evidence for the other findings is in the engagement folder and is
sent on request until the folder is destroyed.
