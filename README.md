# Corvane Lab

The companion repository of *The Complete Ethical Hacking & Penetration
Testing Handbook* by Arslan ud Din Shafiq. It holds the lab that the four
volumes use, the files of every chapter, and the Corvane Range.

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
