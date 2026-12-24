
# Appendix O: Rules of Engagement Template

The scope says *what* may be tested. The rules of engagement say *how*, and what happens when the how goes wrong. The authorization letter says *who allows it*. Volume 1, Chapter 8, showed all three for Corvane, Chapter 39 wrote them for a new client from an empty folder, and Chapter 43 used them for a whole company. This appendix has the papers ready to fill in:

- **O.2** the questions of the first call,
- **O.3** the authorization letter,
- **O.4** a third party's consent,
- **O.5** the rules of engagement,
- **O.6** stop conditions,
- **O.7** the contact sheet, the daily note and the notice of a critical finding,
- **O.8** an amendment,
- **O.9** the check on the morning of the first day.

Text in `[brackets]` is for you to replace. Papers for tests on people and buildings are in Appendix Z, in Volume 3.

> **Warning**
>
> These are starting points, not legal advice. The contract terms around them (liability, insurance, which country's law applies, how personal data is handled) belong in a statement of work or a master agreement that a lawyer has read. And no template makes a signature valid: the person who signs must have the right to.

## O.1 Which Paper Answers Which Question

| Paper | The question it answers | Signed by |
|--------------------------|---------------------------------------------|---------------------------------------------|
| Non-disclosure agreement | What may each side tell others? | Both companies, before the scoping visit |
| Statement of work | What is done, by when, for how much? | Both companies |
| Authorization letter (O.3) | Who allows it, for which systems, until when? | An owner of the systems |
| Third-party consent (O.4) | Does the party that runs this system agree? | That party |
| Rules of engagement (O.5) | How is it done, and what happens when something goes wrong? | The lead tester and the client's technical contact |
| Amendment (O.8) | What has changed since the signature? | The same people who signed what it changes |

: Table O-1. The papers of an engagement, after Table 39-2.

A small client can sign three papers that carry all of this. A large one will want each on its own. Either way, when somebody asks "where does it say you may do this?", you must be able to put a finger on a sentence (39.2).

## O.2 The First Call

| Done | Question | Why |
|-----|--------------------------------------|--------------------------------|
| | Why now? | The reason decides what a useful result looks like |
| | What do you want to know at the end? | A question can be answered. "A pentest" can't |
| | What must never happen? | The first lines of the rules of engagement |
| | Who runs your systems? | Every other party is a consent you need |
| | Has anybody tested before? | Old reports save days |
| | Who reads the report? | It decides the language and the length |
| | Who signs? | Only an owner can authorize |
| | Is anything going on right now? | A test during an incident destroys evidence |

: Table O-2. Eight questions (39.1). Write the answers down while the client talks.

Then three checks of your own, before you offer anything. Is the caller who they say? Look the company up, and call back on the number from its own website. Is there a conflict, of interest or of knowledge, with another client? And can your firm do this work well, all of it? What you can't do well goes on the exclusion list and into the report as not tested.

## O.3 The Authorization Letter

> **AUTHORIZATION TO TEST: `[engagement number]`**
>
> **`[Client's registered name]`** authorizes **`[testing firm]`** to test the security of the systems named below, under the statement of work of `[date]` and the rules of engagement, version `[n]`.
>
> **1. Who may test.** `[Full names of all testers]`. Nobody else.
>
> **2. When.** From `[date, time, time zone]` to `[date, time]`, in the windows of the rules of engagement. This authorization ends on `[date, time]`, or earlier when the signer withdraws it.
>
> **3. What.** `[Each part of the scope on a line of its own: address ranges, names, applications with their versions, accounts provided, offices and sites. For cloud accounts: the account's number and what may be done there.]`
>
> **4. What not.** `[Address ranges and systems that must never be touched, each with its owner. Kinds of test that are excluded: overloading, tests on people, physical entry.]`
>
> **5. Other parties.** These systems belong to, or are run by, somebody else. Their consent is attached: `[party, system, date of consent, what it allows]`. Where no consent is attached, the system is out.
>
> **6. In an emergency.** Stop, and call `[name, number]` or `[name, number]`. The stop word is `[word]`.
>
> Signed for `[client]` by a person entitled to authorize this test:
>
> `[Name, role, place, date, signature]`
>
> Signed for `[testing firm]`:
>
> `[Name, role, date, signature]`

Three things decide whether this letter is worth its paper. The signer can speak for the owner of the systems: a director, or somebody to whom the directors gave that power in writing. An IT manager usually can't, although many will offer. The letter has an end. And section 3 is exact enough to be turned into a scope file that a tool can read (39.3).

## O.4 A Third Party's Consent

A client can't authorize a test of what it doesn't own: a rented firewall, a server shared with a hosting company's other customers, a supplier's device in its warehouse. Ask the owner for something narrow. Narrow is easier to give.

> `[Party]` runs `[system]` for `[client]`. `[Party]` has been told that `[testing firm]` will test `[client]`'s systems from `[date]` to `[date]`, from the addresses `[addresses]`.
>
> `[Party]` agrees that `[exactly what: for example, traffic from these addresses may pass through the firewall to the client's systems, and its staff will not block it]`.
>
> `[Party]` does not agree to `[for example: any test of the firewall itself or of its management service]`.
>
> Contact at `[party]` during the test: `[name, number, hours]`.
>
> `[Name, role, date, signature]`

No answer by the day of signature means no consent, and the system goes out of scope and into the report as not tested. For the big cloud providers, read their published rules for customers' own tests before you ask anybody anything (28.12). And if a system turns out to be somebody else's in the middle of a test, stop: what it shows to anybody may be noted, and nothing may be tried until its owner has agreed (43.6).

## O.5 The Rules of Engagement

A rule belongs here if somebody could check afterwards whether you kept it. "Testing will be done carefully" can't be checked. "At most four connections at a time to any one service" can, from your log and from the server's (39.4).

> **RULES OF ENGAGEMENT, version `[n]`: `[engagement number]`**
>
> **1. Scope.** Only addresses and names in the scope file. Never one in the exclusion file. Checked before the first contact with every new target.
>
> **2. Windows.** Testing only in these windows, in `[time zone]`: `[target or group: days, hours]`. A job that's still running when its window closes is stopped. Times when nothing runs at all: `[for example, month-end, a ship's loading, a daily transmission]`.
>
> **3. Source.** All testing comes from `[addresses]`, which `[name]` holds. `[Whether the client's monitoring team is told the dates.]`
>
> **4. Load.** Nothing that's meant to overload. At most `[n]` connections to a service at a time, and `[n]` requests a second to `[application]`. `[Where the numbers come from, and when they are lowered.]`
>
> **5. Passwords.** `[Which accounts may be guessed against, by a tool or by hand, and how many tries for each account for the whole engagement. Which systems are exempt because a locked account stops work.]`
>
> **6. Proof.** A weakness is proved and no more. No data is changed except test records that are marked as such. Nothing is installed on a system without `[name]`'s word for that case.
>
> **7. People and places.** No tricks on staff, no physical entry, no private devices, `[unless Appendix Z's papers are attached]`.
>
> **8. Personal data.** We look at as little as proves the point, and copy none. A listing that shows the data is there is evidence. Its content is not.
>
> **9. What we leave behind.** Everything the test creates (accounts, files, sessions, changes) is written into a ledger and gone by `[date, time]`. `[Name]` checks.
>
> **10. Critical findings.** A finding is critical when a stranger could use it today to do serious harm with little skill, when there are signs that somebody already has, or when it could endanger a person. It's reported by telephone to `[name]` within `[30 minutes]` and to `[name]` within `[the hour]`, and in writing the same day. `[High findings: by the end of the day.]`
>
> **11. Evidence.** `[What is collected, where it's kept, who can read it, when it's sealed, and the date on which it's destroyed. See Appendix Q.]`
>
> **12. Stopping and contacts.** The stop conditions and the contact sheet are attached and are part of these rules.
>
> Agreed: `[lead tester, date]`, `[client's technical contact, date]`

Don't copy a number from one client to the next without asking whether it fits. Chapter 39's rule on passwords took three drafts and one more talk with the administrator, because the first two drafts would have locked accounts while keeping to their own text.

## O.6 Stop Conditions

A stop condition is an event at which testing stops without anybody having to decide. The weighing is done in advance, at a table, because a tester in the middle of something interesting is the worst person to do it (39.9).

| You see | You stop | Then |
|---------------------------------------------|-------------------|---------------------------------------------|
| Anything that could endanger a person | Everything | Call `[decision-maker]` |
| A system stops answering or behaves oddly after something you did | Work on that system | Tell `[technical contact]` at once, with the time and your last command |
| Signs that somebody else is in the systems, or has been | Everything | Call `[decision-maker]` by voice. Touch nothing more |
| A way into an excluded system, or a system whose owner you can't name | Work on that path | Call `[decision-maker]`. Don't follow it to see where it goes |
| Data of a kind nobody planned for | Looking | Close it. Note where it is, not what it says |
| Your own machine or your access may be in the wrong hands | Everything | Call your colleague and `[decision-maker]` |
| Anybody on the contact sheet says stop, or says the stop word | Everything | Stop first. Ask why afterwards |

: Table O-3. Seven stop conditions, after Table 39-10. Add the client's own.

A restart is in writing, from the person who may authorize the test, and says what continues.

## O.7 Three Short Papers for the Test Days

**The contact sheet.** One page, printed, in your bag, because the laptop may be the thing that fails.

| Who | Role | Tell them | How | When |
|-----------------|-----------------------|---------------------------------------------|------------------------|------------------|
| `[name]` | Technical contact | Start and end of each day; anything odd; critical findings | `[in person, telephone]` | `[hours]` |
| `[name]` | Decision-maker | Critical findings; a stop; any change of scope | `[telephone]` | `[any hour]` |
| `[name, company]` | A third party's contact | "Was that you?", both ways | `[number]` | `[hours]` |
| `[name]` | Lead tester | | `[mobile]` | Always in a window |
| `[name]` | Second tester, reviewer | Takes over if the lead can't be reached | `[number]` | Always |

: Table O-4. The contact sheet. Urgent things go by voice, and findings never travel in the clear.

**The daily note.** Three paragraphs to the technical contact and the decision-maker, at the same hour every day (39.7):

> **`[Engagement]`, daily note, `[date]`**
>
> **Done:** `[what was tested, with times of anything that ran long or was stopped]`.
>
> **Tomorrow:** `[what's planned, and in which windows]`.
>
> **Unusual:** `[anything odd, or "nothing"]`. Calls made or received: `[list, or "none"]`.

**The notice of a critical finding.** First by voice, in four sentences: what it is, what it means, what you did, what you suggest. Then in writing the same day, by the encrypted channel agreed at the kick-off:

> **`[Engagement]`: critical finding, `[date]`**
>
> **What:** `[one sentence, without technique]`.
>
> **Meaning:** `[what a person without special skill could have done]`.
>
> **What we did:** `[each action with its time. What was changed or opened: nothing.]`
>
> **Told:** `[who, how, at what time]`.
>
> **Done since:** `[the client's first repair, and your check of it, with times]`.
>
> **Still open:** `[what the first repair doesn't cover]`.
>
> **What we don't know:** `[for example, whether anybody used it before us, and how far back the logs go]`.

The last paragraph is the one that's usually missing. A notice that says only what you know leaves the reader to assume the rest.

## O.8 An Amendment

Scope changes on paper first, in your tools second, and in your behavior third. Never the other way round (39.2).

> **AMENDMENT `[n]` to the authorization of `[date]`: `[engagement number]`**
>
> From `[date, time]`, `[system, with every address it has]` is `[taken out of / added to]` the scope, because `[reason]`. The rules of engagement become version `[n]`. Everything else stands.
>
> `[The same signers as the paper it changes, with dates and times]`

## O.9 The Morning of the First Day

| Done | Check | In this book |
|-----|------------------------------------------------------------------|-----------|
| | The authorization is signed, by an owner, and today lies inside its dates | 39.2 |
| | Every consent that it depends on is attached | 39.2 |
| | The scope and exclusion files say what the papers say, amendments included | 39.3 |
| | The windows are a file that a tool can read, with a time zone | 39.5 |
| | The contact sheet is printed, and the numbers have been tried | 39.7 |
| | The test accounts work, and belong to nobody | 43.4 |
| | The evidence folder is on an encrypted disk, and its date of destruction is written in it | 39.8 |
| | The ledger is empty, and you know how to add a line | 39.6 |
| | Your source addresses are the ones in the rules | 39.4 |

: Table O-5. Nine checks before the first packet.

The third check is one command, run before the first contact with every new target, and not by eye:

```bash
root@kali:NQ-2027-01# python3 ~/ch39/inscope.py scope/scope.txt \
    scope/exclude.txt 10.60.20.12 10.60.61.12 192.0.2.34 192.0.2.36 \
    10.60.50.7
10.60.20.12        in scope
10.60.61.12        OUT OF SCOPE
192.0.2.34         OVERLAPS EXCLUSION 192.0.2.34/32
192.0.2.36         in scope
10.60.50.7         OUT OF SCOPE
```

Chapter 39's `window.py` does the same for the hour:

```bash
root@kali:NQ-2027-01# window.py internal --at 2027-06-28T15:10+02:00; \
    echo "exit $?"
Mon 28 Jun 2027, 15:10 +0200 (13:10 UTC)
CLOSED: no window for internal at this time
exit 1
```

The companion repository has these papers as files, in the template folder of Chapter 39's practical project.
