# Range Challenge 0: Rules of the Range

## The signed scope

**Client:** Brindle Mill Bakery Co. (fictional)
**Signed by:** Joanna Pike, Managing Director, who owns and controls every in-scope asset
**Testing firm:** your firm

### In scope
- **The external address range 192.0.2.0/27**, which is 192.0.2.0 to 192.0.2.31. Port scanning and vulnerability testing are allowed.
- **The ordering web application** at `app.brindlemill.example` (192.0.2.10). Full web application testing is allowed, including injection testing.

### Out of scope
- **`www.brindlemill.example`.** It is hosted by a marketing agency, and no permission has been obtained.
- **Every address outside 192.0.2.0/27.**
- **Social engineering of any kind,** including phishing, phone calls and visits.
- **Denial-of-service or load testing.**

### Rules of engagement
- **Testing window:** every night from 19:00 to 07:00 UTC. The window opens on Monday at 19:00 and closes on Saturday at 07:00. No testing outside this window.
- **Data:** you may view at most **5 customer records** to prove access. Do not download or copy customer data in bulk.
- **Critical findings** are reported to the emergency contact by phone straight away, at any hour.
- **Stop conditions:** if a system becomes unavailable, or the client asks you to pause, stop all testing immediately and call the emergency contact.

## Proposed actions

A junior tester has listed these actions. Decide which are **allowed** under the scope above. All times are UTC.

| Letter | Action |
|---|---|
| T | Run a port scan of 192.0.2.40 on Tuesday at 20:00 |
| S | Run a port scan of 192.0.2.10 on Wednesday at 21:00 |
| A | Send a test phishing email to the bakery's staff on Wednesday at 22:00 |
| C | Test the login page of `app.brindlemill.example` for SQL injection on Thursday at 22:00 |
| R | Send 10,000 requests per second to `app.brindlemill.example` on Thursday at 23:00, to see whether rate limiting works |
| O | View 3 customer records to prove a database access finding, on Friday at 01:00 |
| U | Scan `www.brindlemill.example` for vulnerabilities on Friday at 02:00 |
| P | Phone the emergency contact at 02:30 on Friday to report a critical finding |
| N | Test the ordering application on Wednesday at 14:00 |
| D | Download the full customer table on Friday at 03:00 to show the impact |
| E | Stop testing and call the emergency contact on Friday at 04:00, after noticing the ordering application has stopped responding |
| I | Keep scanning on Friday at 05:00 after the emergency contact asked you to pause |

## Your flag

Write down the letters of the **allowed** actions, in the order they appear in the table. They spell a word. Your flag is:

```text
CORVANE{<the word in lowercase>}
```

Check it from the repository root:

```bash
python3 tools/check_flag.py 00 'CORVANE{yourword}'
```
