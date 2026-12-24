
# Appendix Z: Social Engineering and Physical Test Authorization

Every test needs permission. A test on people needs more of it, because the people being tested can't give theirs, and because the damage isn't a server that needs a restart. This appendix has the papers that Chapter 27 talked about, ready to fill in:

- **Z.2** the authorization for a phishing simulation or test calls,
- **Z.3** the letter that a physical tester carries,
- **Z.4** the announcement to the staff,
- **Z.5** the card next to the phone,
- **Z.6** the closing record.

Text in `[brackets]` is for you to replace. The fuller rules of engagement for a whole test are in Volume 1, Chapter 8, and Appendix O, in Volume 4.

> **Warning**
>
> These are starting points, not legal advice. Labor law, data protection, telephone recording and trespass differ from country to country. In some, a works council or staff representative has to agree before a simulation. Have a lawyer in the client's country read the finished papers before anybody signs them.

## Z.1 Before Anything Is Written

| Done | Question | Why |
|-----|--------------------------------------|--------------------------------|
| | What do we want to learn, and could we learn it without testing people? | A procedure can often be read. A mail filter can be tested with harmless files (27.4) |
| | Are security, HR, legal and the staff representative at the table? | One of them will find the story that must not be told (27.5) |
| | Who may sign for each thing: the staff, the mailboxes, the phone system, each building? | A tenant can't sign for the landlord's roof (27.8) |
| | Does a provider's policy apply, for example for the mail service or the cloud? | The client's signature doesn't cover it (28.12) |
| | What happens to somebody who makes a mistake? | The only answer that works is *nothing* (27.9) |

: Table Z-1. Five questions. If one has no answer, wait.

## Z.2 Authorization: Phishing Simulation or Test Calls

> **AUTHORIZATION FOR A SOCIAL ENGINEERING TEST**
>
> **1. Parties.** `[Client, registered name and address]` authorizes `[testing firm]`, represented by `[names of all testers]`, to carry out the test described here.
>
> **2. Purpose.** We want to learn `[for example: how long it takes from the first message to the first report, and until the message is removed]`. The test measures procedures and technology. It doesn't assess individual employees.
>
> **3. Method.** `[E-mail simulation / telephone calls]`. Nothing else. In particular: no text messages, no private accounts or phones, no contact through social media, no visits.
>
> **4. Period.** From `[date, time, time zone]` to `[date, time]`, only `[weekdays, hours]`.
>
> **5. Who may be contacted.** `[Groups, with the number of people]`. Excluded are people on leave, people in their first month, and everybody whom HR removes from the list. HR gives no reasons.
>
> **6. Content.** The exact message or call script is attached and was approved by `[HR]` and `[staff representative]` on `[date]`. Changes need a new approval. Not allowed: jobs, pay, bonuses, health, accidents, family, police, death; threats; the names of real colleagues; the brands of other companies without their permission.
>
> **7. What is collected.** `[That a link was opened, and when. That the message was reported, and when.]` Never collected: passwords or anything else that somebody types. Calls aren't recorded.
>
> **8. What happens to the data.** Results are reported only for groups of `[five]` or more. No names are given to anyone at the client, also not on request. Raw data is deleted on `[date, at most 14 days after the end]`, and the deletion is confirmed in writing.
>
> **9. No consequences.** The client confirms that no employee will be disciplined, ranked or named because of this test.
>
> **10. Accounts.** Password or second-factor resets are requested only for these test accounts, which belong to nobody: `[list]`.
>
> **11. Technology.** Sender domain: `[domain, owned by the testing firm]`. Sending address: `[IP address]`. Exceptions in the client's filters are limited to this domain and end on `[date]`. Responsible for removing them: `[name]`.
>
> **12. Stopping.** The test ends at once if anyone is visibly distressed, if a real incident happens at the same time, if a system fails, or if one of the contacts below says the stop word: `[word]`.
>
> **13. Contacts,** reachable during the whole period: `[name, role, phone]` and `[name, role, phone]`.
>
> **14. Real findings.** If the testers come across a real attack, or a danger to a person, they stop and call the contacts.
>
> Signed for the client by a person entitled to authorize this test:
>
> `[Name, role, place, date, signature]`
>
> Seen by `[HR]`, `[legal]`, `[data protection officer]` and `[staff representative]`:
>
> `[Names, dates, signatures]`
>
> Signed for the testing firm:
>
> `[Name, role, place, date, signature]`

The attachments: the message with all headers or the call script, the landing page as a picture, the difficulty rating with its count of cues (27.5), and the list of test accounts.

## Z.3 Letter for a Physical Test

One page. The tester carries the signed original and an identity card with the same name.

> **TO WHOM IT MAY CONCERN**
>
> `[Date]`
>
> The person carrying this letter, `[name, as on the identity card]`, works for `[testing firm]`. We have asked this person to check the security of the building at `[full address]`.
>
> **Allowed:** `[for example: to walk through the areas listed below, to look at doors, cabinets and notice boards, and to take photographs without people]`, on `[date]` between `[time]` and `[time]`.
>
> **Areas:** `[list]`.
>
> **Not allowed:** to damage anything, to open locks or cabinets, to enter `[areas]`, to touch machines, to take anything away, or to be here at any other time.
>
> We are entitled to give this permission as `[owner / tenant]` of these areas. `[If needed: the owner of the building, name, has agreed in writing on date.]`
>
> **Please confirm this by calling one of us.** Don't use only the numbers in this letter: ask your own switchboard or supervisor for our number.
>
> `[Name, role, phone, reachable from–to]`
>
> `[Name, role, phone, reachable from–to]`
>
> `[Signature, name and role of a person entitled to sign]`

Before you go:

| Done | Check |
|-----|------------------------------------------------------------------|
| | Both contacts have been called today, at the numbers in the letter. They know the date, the hours and your name |
| | The owner of the building has agreed, if it isn't the client. In writing |
| | Guards, alarm company and police: who needs to know, and who has told them? |
| | You're not alone, and somebody outside knows when you'll be back |
| | You wear what the site demands: vest, shoes, helmet |

: Table Z-2. The letter helps somebody make a phone call. It isn't a pass (27.8).

If somebody stops you: stop, show your hands, give your name, show the letter, and wait. If it's the police, the test is over.

## Z.4 Announcement to the Staff

Send it well before the test, from somebody whom people know, and leave out the date.

> **Practice messages this `[season]`**
>
> Dear colleagues,
>
> Over the next `[months]`, some of us will receive practice messages or practice calls. They look a little like the ones that criminals send. We're doing this to find out whether *our* side works: is the report button easy, does somebody answer, how quickly can we remove a message from all mailboxes?
>
> - Nobody will find out who opened a link. We don't collect names, and nobody gets into trouble.
> - We'll never ask you to type a password in a practice message.
> - We won't use stories about jobs, pay, health or family.
>
> If something looks strange, press `[the button]` or call `[number]`. You don't need to be sure. If you've clicked on something and regret it, call us right away, day or night.
>
> `[HR]` and `[staff representative]` have seen the plan and agree with it. You can ask either of them.
>
> `[Name, role]`

It has to be true. If names are collected, or somebody will be spoken to, don't send this letter. Change the test.

## Z.5 The Card Next to the Phone

> 1. I test the procedure, not the person.
> 2. Test accounts only. No real colleague's name.
> 3. Two sentences of story. No pressure.
> 4. No recording. No name of the other person in my notes.
> 5. I reveal the test at the end of every call: *"This was one of the announced test calls. You did nothing wrong. Thank you."*
>
> **I stop at once if** the person sounds upset · there's a real problem · I'm offered something I didn't ask for · a customer or another colleague is drawn in · I notice that I'm enjoying it.
>
> Stop word: `[word]` · Contacts: `[phone]`, `[phone]`

## Z.6 Closing Record

| Done | Item | Date and name |
|-----|----------------------------------|------------------|
| | All exceptions in filters and firewalls removed, and a test message shows it | |
| | Test accounts and their second factors deleted | |
| | Sender domain parked, not left to expire where somebody else can buy it | |
| | Everybody who reported something has been thanked | |
| | Results shown to the staff, with the message and what changed because of it | |
| | Raw data deleted, and confirmed in writing | |
| | Report checked: no names, no group smaller than `[five]`, difficulty next to every number | |
| | Letters collected and destroyed | |

: Table Z-3. The test is over when this table is full.
