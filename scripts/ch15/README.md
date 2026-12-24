# Chapter 15 companion files

LAB ONLY. The passwords in the `.json` files belong to three of the
portal's four test accounts, which exist only in the lab. They're
published with the book. Never use them, or anything like them,
anywhere else.

| File | What it's for |
|---|---|
| `alice.json` | Sign-in details for Alice Admin, customer admin at Pentest Company A |
| `adam.json` | Sign-in details for Adam User, customer user at Pentest Company A |
| `ben.json` | Sign-in details for Ben User, customer user at Pentest Company B |
| `desktop.sh` | Starts Kali's virtual desktop for Burp Suite and ZAP, at `http://127.0.0.1:6080/vnc.html` on the host |
| `firefox-proxy.sh` | Opens Firefox ESR with its own profile that uses Burp (`burp`) or ZAP (`zap`) as its proxy and trusts that tool's certificate |
| `endpoints.txt` | The portal's GET endpoints, for `rolecheck.sh` |
| `rolecheck.sh` | Requests every endpoint as each account and prints the status codes as a grid (section 15.10) |
| `checklist.md` | The test coverage checklist for the practical lab |

Keep your own notes and evidence next to these, as section 15.11
describes: `notes.md`, `checklist.md` and an `evidence/` folder.
