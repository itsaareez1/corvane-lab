# Corvane Lab

A free penetration testing lab that runs on your own computer with Docker.
You start it with a few commands, it is sealed off from your home network,
and every target in it runs on your own machine.

This is the companion repository of [*The Complete Ethical Hacking &
Penetration Testing Handbook*](https://ethicalhackinglab.com/) by Arslan ud
Din Shafiq. It holds the lab that the four volumes use, the files of every
chapter, and the Corvane Range.

## What you can practise here

- Web and API testing: authentication, injection, cross-site scripting,
  server-side request forgery and business logic, most with a vulnerable
  build and a fixed build to compare (Chapters 15 to 21)
- Network, Windows, Linux and Active Directory assessment (Chapters 23 to 25)
- Wi-Fi testing on simulated radios, so you need no wireless adapter
  (Chapter 26)
- A closed mail lab, a made-up cloud account, a small Kubernetes cluster
  and a virtual phone (Chapters 27 to 30)
- Exploit development, reverse engineering, firmware and an industrial
  protocol rig (Chapters 31 to 34)
- A local language model to test (Chapter 35)
- The defender's side: detection rules, incident response and forensics on
  what the attacks leave behind (Chapters 37 and 38)

The book explains each lab step by step. The lab is free whether you buy
the book or not.

| | |
|---|---|
| The books | [Volume 1: foundations, labs and reconnaissance](https://ethicalhackinglab.com/volume-1-foundations-labs-reconnaissance/) · [Volume 2: web, API and application security](https://ethicalhackinglab.com/volume-2-web-api-application-security-testing/) · [Volume 3: infrastructure, identity, cloud and mobile](https://ethicalhackinglab.com/volume-3-infrastructure-identity-cloud-mobile/) · [Volume 4: advanced research, red teaming and defense](https://ethicalhackinglab.com/volume-4-advanced-research-red-teaming-defense/) |
| Video lessons | [One for each chapter, free on YouTube](https://www.youtube.com/playlist?list=PLLwlL-gKg7Dk) |
| Corrections | [`ERRATA.md`](ERRATA.md) |

Corvane Logistics is a made-up company. Every machine here runs on your
own computer, and nothing in this repository is meant to be pointed at
anybody else's.

## Before you start

**Test only what you own, or what you have written permission to test.**
The book's Legal and Ethical Notice and Chapter 1 explain why. `SAFETY.md`
has the short version and the lab's own rules.

You need Docker, about 4 GB of memory and 5 GB of free disk for the
first lab. Later chapters need more; Appendix S of Volume 4 lists what
each chapter starts and what it costs. Chapter 2 builds the lab step by
step:

```bash
cd lab
docker compose up -d --build
sudo ./host_firewall.sh on      # Linux; macOS and Windows: no sudo
./verify_lab.sh
```

Every check must say PASS before you go on. `lab/README.md` has the
details and the firewall step for your operating system.

## What is where

| Folder | What it holds |
|---|---|
| `lab/` | Compose files and build files for every machine, with pinned versions |
| `scripts/chNN/` | The scripts, data and configuration files of Chapter NN |
| `scripts/appendix-e/` | The Python recipes of Appendix E |
| `challenges/` | The Corvane Range: one folder for each challenge |
| `mobile/` | The mobile lab of Chapter 30 |
| `captures/` | Packet captures used in Volume 1 |
| `templates/` | The papers of Appendices N, O, P, Q and Z as files you can edit |
| `tools/` | The flag checker and the repository's own checks |

Some chapters need tools or data that this repository doesn't
redistribute. Each of those chapters has a fetch script that says what
it downloads, from where, how large it is, and which fingerprint it
expects. Read the script before you run it.

## The Corvane Range

Each chapter ends with a challenge. Its briefing is in the book and in
`challenges/challenge-NN/`. Check a flag with:

```bash
python3 tools/check_flag.py 12 'CORVANE{your_answer}'
```

The repository stores only a hash of each answer. Solutions are in the
instructor edition, not here.

## When a lab breaks

Tools and images change after a book is printed. `ERRATA.md` lists
corrections to the book and notes on tool changes. If something doesn't
match the page, look there first, then at the chapter's "When It Doesn't
Work" section.

Corrections are welcome: send a WhatsApp message to +92 304 1280395 with the chapter,
the section and what you saw.

## Checks

```bash
python3 -B tools/repo_check.py
```

runs the static checks: file sizes, shell and Python syntax, Compose
files, and the flag table. The same checks run on every change through
`.github/workflows/checks.yml`.

## License

The code is under the MIT License (`LICENSE`). The documents and
templates are under Creative Commons Attribution-NonCommercial 4.0
(`LICENSE-DOCS.md`). Third-party software that the fetch scripts download
keeps its own license.
