# The Chapter 38 lab: one workstation's week, and a sandbox

Everything here runs inside one container, `kali-dfir`, which has no
network card (`network_mode: none`). Start it from `corvane-lab` with
`./scripts/ch38/dfir.sh start`; the script's first lines list its other
commands.

## What is downloaded

`fetch38.sh` fetches four files into `dl/` and checks each against a
fingerprint: Debian 13's "genericcloud" image (build 20261209-2687,
344 MB), one symbol file for Volatility from the community collection
Abyss-W4tcher/volatility3-symbols (2.2 MB), and Debian's packages
`strace` and `libunwind8` (1.5 MB). Nothing else is downloaded, and the
virtual machine itself never goes online.

## How the evidence is made

`dfir.sh week` (script `mkweek.sh`) starts an x86-64 virtual machine,
`tw-ws07`, three times under QEMU, with its clock set to 2, 3 and
4 June 2027, and a script plays the technician's sessions over SSH.
On the third day it writes the machine's memory (`dump-guest-memory`),
pauses the machine and copies its disk. This takes 16 to 20 minutes on
an ARM computer, where the x86 processor is imitated in software.

Things to know, because the chapter says them too:

- **The week is compressed.** Each "day" lasts a few minutes.
- **Nothing in the disk or the memory is edited by hand.** They are
  what a running Debian system wrote.
- **The packets' times are shifted.** They are captured by the
  container, whose clock shows the real date, and are then moved as a
  whole onto the story's dates (`netlog.py`). The distances between
  packets are untouched.
- **The files in `evidence/` carry the hand-over time** of the story
  (7 June 2027 15:40 UTC), set with `touch`, and are read-only.
- **The custody record is written by `custody.py`** from the real
  sizes, times and fingerprints of your run.
- **What differs between runs:** the fingerprints of the three
  evidence files, seconds (a login may fall one or two seconds earlier
  or later), process numbers, inode numbers, memory addresses and port
  numbers. The story, the file names and the order of events don't.
- **`la57=off`.** The virtual processor is started without five-level
  page tables, because Volatility 3 2.28.2 lists no processes in an
  image of a kernel that uses them.

## The sample

`samples/` and `www/` hold programs built from
`instructor/vol4/ch38-sample/` in the instructor materials. They are
synthetic and written for this book:

- They do nothing unless the file `/etc/corvane-lab` exists. Only the
  lab's virtual machine has it.
- They read one file of made-up data and send it to a name under
  `.example`, a top-level name that can't be registered.
- They have no code to take commands, to spread or to hide.
- They are x86-64 programs. On an ARM computer they can't run outside
  the virtual machine at all.

Keep them in the lab anyway, and handle them as the chapter teaches.

## The sandbox

`det` (inside the container) starts a fresh copy of the workstation's
first-day state on a bridge that ends inside the container, together
with `fakenet.py`, which answers every DNS question with its own
address and every HTTP request with `ok`. `det` without arguments
prints its commands.

## The Windows practice logs

The ten files in `scripts/ch38/winlogs/` are from Michel de
Crevoisier's collection EVTX-to-MITRE-Attack
(github.com/mdecrevoisier/EVTX-to-MITRE-Attack), published under CC0.
They are unchanged except for their names; `SOURCES.tsv` gives each
file's original path, and `SHA256SUMS` their fingerprints. They are
real logs from that author's test network and have nothing to do with
the book's story.

## Range Challenge 38

`challenges/challenge-38/office.pcap` was recorded in this sandbox
with a third build of the sample (`labeld`) and made-up data. How it
was made is in the instructor materials (`range38.sh`).
