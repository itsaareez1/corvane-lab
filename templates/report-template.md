
# Appendix N: Penetration Testing Report Template

Chapter 40 wrote a report of 210 findings and took it apart, note by note. This appendix is the same report with Corvane taken out: its skeleton, ready for your own client. It has

- **N.2** the sections, and who each one is for,
- **N.3** the cover,
- **N.4** the summary,
- **N.5** scope and limits,
- **N.6** the page for one finding, as text and as a file,
- **N.7** the plan and the retest,
- **N.8** the letter for outsiders,
- **N.9** the checks before it leaves.

Text in `[brackets]` is for you to replace. The section numbers in the right-hand columns point into Chapter 40, where each part is explained with an example.

> **Warning**
>
> A filled-in report is a list of ways into somebody's company. It's sent encrypted, to the people named on its cover and to nobody else, and your own copy has a date on which it's destroyed (39.8). The template is harmless. Every copy of it that you fill in isn't.

## N.1 Before You Write

| Done | Item | Why |
|-----|----------------------------------|--------------------------------|
| | Every finding has a number that will never change, and a line in a register | Numbers are how the client, the owners and next year's testers talk about it (40.11) |
| | Every finding has one cause and one owner | A finding with two owners has none (40.2) |
| | The day on which the status is frozen has been chosen, and it's on the cover | Things get fixed while you write (40.12) |
| | Each rating has been checked by a second person | A rating that changes after delivery costs more trust than any typing error (39.10) |
| | You know who reads which part | The board reads one page. Write that page for the board (40.1) |
| | The evidence is fingerprinted, and nothing in it is a secret in clear text | A password in a screenshot is a new finding, made by you (40.3) |

: Table N-1. Before the first sentence.

## N.2 The Sections

| Section | Length | For | What it must do |
|-------------------------------------|----------------|-------------------------------|---------------------------------------------|
| Cover and document control | 1 page | Everybody | Say what this is, which version, and who may have it |
| 1. Summary | 1 page | Whoever pays and decides | Stand alone: the answer, the numbers, the pattern, the decisions |
| 2. What We Tested, and What We Didn't | 1 page | The security lead; any auditor | Scope, dates, method in a line each, and the limits |
| 3. The Results in Numbers | 1 to 2 pages | The security lead | By area, by rating, by status, by owner |
| 4. Risks to the Business | 1 to 2 pages | The security lead, the sponsor | Findings grouped by what could happen |
| 5. Causes | 1 to 2 pages | The security lead | Why it keeps happening, with one change for each cause |
| 6. Plan | 1 page | The owners | What's late, what comes first, by when |
| 7. Findings in Detail | 1 page each | The owners | The form of N.6 |
| 8. The Retest | half a page | The security lead | What will be checked, when, and how it's reported |
| A. Register of All Findings | as long as it is | The owners; next year's testers | Every finding, with its rating and state |
| B. How We Rate | half a page | Anyone who disputes a rating | The scales, in words (Appendix R) |
| C. Method | half a page | An auditor | Which standards, which tools, where the details are |
| D. Evidence | as long as it is | An auditor | File names and fingerprints |

: Table N-2. The sections of a report, after Table 40-16.

A test with eight findings needs sections 1, 2, 6 and 7 and the appendices. Sections 3 to 5 earn their pages from about thirty findings up, when a reader can no longer see the pattern by reading the list.

## N.3 Cover and Document Control

> **`[Client's registered name]`**
>
> **`[Title, for example: Security Testing 2027, Final Report]`**
>
> | | |
> |---|---|
> | Engagement | `[number]` |
> | Version | `[1.0, date]` |
> | Status of findings | as on `[date]` |
> | Prepared by | `[firm]`: `[name]`, lead tester; `[name]`, reviewer |
> | Classification | Confidential. For the people named on this page only. |
>
> **Who has this document.** `[Sponsor]`, `[security lead]`, and the owners of findings: `[names]`. `[Who receives the summary only.]` Our copy is destroyed on `[date]`.
>
> **Versions.** `[0.1, date: draft to ...]`. `[0.2, date: after the read-through with the owners; n corrections of fact, n owners changed, n ratings changed]`. `[1.0, date: this version]`.
>
> **How to read it.** Section 1 stands alone. Sections 2 to 6 are for the people who run security at `[client]`. Section 7 and the appendices are for the people who fix things.

The version line says what the client's read-through changed. An auditor who wonders whether the client edited its own report finds the answer there.

## N.4 The Summary

One page, without a finding number, a tool's name or an abbreviation that the reader would have to look up.

> **What you asked.** `[The questions the client wanted answered, in the client's words. Two at most.]`
>
> **The short answers.** `[Each question, answered in a sentence that starts with yes or no. Then what still stands in the way, counted: "Three things ..."]`
>
> **What we did.** `[When, in how many rounds, on what. One sentence for each round.]`
>
> **What we found.** `[The numbers: how many findings, how many of each rating, and the one or two that the reader has to know about by name.]`
>
> **Where you stand.** `[What's closed, what's open, and what's late, on the day of the status.]`
>
> **The pattern.** `[What the findings have in common. Two or three causes in plain words.]`
>
> **What we ask you to decide.** `[Up to three decisions, each one something that only this reader can decide: an owner, money, a rule. Not "fix F74".]`
>
> **What comes next.** `[The retest, with its month, and the next test.]`

Read it aloud before it goes (40.10). If you run out of breath in a sentence, the board will run out of patience in the same place.

## N.5 Scope and Limits

A table of what was tested, when and how, with one line for each part of the scope. Under it, the limits, as a list. This is the page that a reader opens after an incident, to learn what the test could not have found.

> These limits apply:
>
> - `[What was tested on a copy and not in production.]`
> - `[What was only observed, or reviewed from exports.]`
> - `[What was excluded, and at whose wish.]`
> - `[What there wasn't time for: rooms, sites, systems not visited.]`
> - `[What belongs to another report.]`
> - A status of *fixed* is `[client]`'s statement. Only *retested* means that we have seen it.

## N.6 One Finding

> **`[Number]`. `[Title: one sentence that says what is wrong, and is still true when read alone]`**
>
> | | |
> |---|---|
> | Rating | `[Critical / High / Medium / Low]` (CVSS 3.1 base score `[n.n]`, `[vector]`) |
> | Why this rating | `[Only where the rating differs from the score's band, or where there's no score]` |
> | Where | `[System, part, version: exact enough to find without you]` |
> | Found | `[date]` |
> | Status on `[date]` | `[open / fixed / retested / accepted until date]` |
> | Owner | `[one name]` |
> | Cause | `[one of the report's causes]` |
>
> **What we found.** `[Two or three sentences. Facts, in the past tense. What you saw, not what you think about it.]`
>
> **Why it matters.** `[The consequence for this business: whose data, which service, what it would cost. No attacker in a hood.]`
>
> **How to see it again.**
>
> 1. `[Starting point: which account, from where.]`
> 2. `[One action for each step, with what the reader should then see.]`
> 3. `[The last step says where you stopped, and what you didn't do.]`
>
> **Evidence.** `[File names. Their fingerprints are in Appendix D.]`
>
> **What to do.**
>
> | Recommendation | Who | When |
> |---|---|---|
> | `[Stop it: what removes the danger today]` | `[name]` | `[date]` |
> | `[Fix it: the repair in this system]` | `[name]` | `[date]` |
> | `[Fix the kind: what keeps it from coming back elsewhere]` | `[name]` | `[date]` |
>
> **Retest.** `[Date, what was tried, what happened. Or: not yet retested.]`
>
> **References.** `[A CWE number; the client's own standard; one guide. Not a wall of links.]`

Chapter 40 keeps each finding in a small file, so that a program can build every document from it and check it against the register. The same finding as a file:

```yaml
id: [number]
title: [one sentence]
severity: [Critical | High | Medium | Low]
cvss: [vector, or leave the line out]
score: [n.n]
severity-reason: >-
  [only where rating and score differ]
where: [system, part, version]
found: [YYYY-MM-DD]
status: [open | fixed | retested | accepted]
summary: >-
  [what we found]
impact: >-
  [why it matters]
steps:
  - [first step]
  - [last step: where we stopped]
evidence:
  - [file name]
fix:
  - what: [recommendation]
    who: [name]
    when: [date]
retest: >-
  [date and result]
refs: [CWE-nnn, "the client's standard"]
```

The checker reads these files and refuses a report in which a page and the register disagree:

```bash
root@kali:ch40# ./check.py
F21    ok
F70    ok
F105   ok
F123   ok
F125   ok
F198   ok
6 findings, 0 things to fix
```

## N.7 The Plan and the Retest

> **6. Plan.** The order below is ours; the dates are `[client]`'s to set. `[Client's policy, if it has one: so many days for each rating.]`
>
> **First:** `[what's already past its date, counted, with what each one needs: a date and a name, or a signed acceptance]`.
>
> **Then:** `[what the findings have in common: the one change that closes many]`.
>
> **Then:** `[the rest, by rating and by owner]`.

> **8. The Retest.** In `[month]` we check every fix that we haven't seen: `[n]` findings that are reported as fixed or are partly fixed. Open findings aren't retested, because there's nothing to check. After the retest `[client]` receives a letter with one line for each finding: closed, still open, or changed.

A retest answers one question for each finding: does the proof from the report still work? It doesn't look for new flaws, and its letter says so (40.8).

## N.8 The Letter for Outsiders

Customers, insurers and auditors ask for proof that a test took place. They don't get the report. They get half a page that says what was done and can't be stretched to say more:

> `[Client]` has asked us to confirm the following, and has agreed that this letter is shown to `[its customers]`.
>
> 1. Between `[date]` and `[date]` we carried out security tests for `[client]` under the engagement `[number]`. The tests covered `[the scope, in a sentence]`.
> 2. The tests were done by hand, with the help of tools, following `[the standards you followed]`.
> 3. We reported our findings to `[client]` as we made them, and in a final report dated `[date]`.
> 4. On `[date]`, `[what the state was, in numbers: how many findings rated critical were open; how many fixes you've checked yourself, and how many the client reports as fixed]`.
>
> This letter does not list findings, and it is not a certificate. A test covers what was in scope during the days of the test, and no test can show that a system has no flaws. Questions about details should go to `[client]`, which decides what it shares.

Point 4 separates what you've seen from what you've been told. The last paragraph is the one you'll be asked to leave out. Don't.

## N.9 Before It Leaves

| Done | Check | In this book |
|-----|------------------------------------------------------------------|-----------|
| | Every number in the summary can be counted again from the register | 40.11 |
| | No finding has two ratings: one in a table and another on its page | 40.2 |
| | Every score comes from its vector, computed and not typed | 40.4 |
| | Every step of every finding was read by someone who wasn't at the test | 39.10 |
| | No password, key or token is readable, in the text or in a picture | 40.3 |
| | No sentence blames a person or a team, and what was good is said too | 40.10 |
| | The limits of N.5 are complete, including what there wasn't time for | 40.12 |
| | The owners have read their findings and corrected the facts. No rating changed for the asking | 40.9 |
| | The summary was read aloud | 40.10 |
| | The file is encrypted, and the passphrase travels another way | 39.8 |

: Table N-3. Ten checks. The first three can be left to a machine.

The companion repository has this template as a file, and Chapter 40's `build.py`, which makes the report, the board's page and the letter from one register.
