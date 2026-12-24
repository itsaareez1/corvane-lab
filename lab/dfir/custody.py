#!/usr/bin/env python3
"""custody.py EVIDENCE WORK: write the hand-over record of the case.

The times are the workstation's (story dates): the moment of the
memory dump is the capture's shifted clock at that moment.
"""
import hashlib
import os
import sys
import time

E, W = sys.argv[1:3]


def sha(name):
    h = hashlib.sha256()
    with open(os.path.join(E, name), "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def num(name):
    return float(open(os.path.join(W, name)).read())


dump = num("fri.story") + num("fri.dump") - num("fri.real")
fmt = "%Y-%m-%d %H:%M UTC"
t_mem = time.strftime(fmt, time.gmtime(dump))
t_disk = time.strftime(fmt, time.gmtime(dump + 60))
items = [
    ("TW-01", "tw-ws07-memory.elf", t_mem,
     "Memory of the virtual machine tw-ws07, 512 MB. Written by the\n"
     "  hypervisor (QEMU, dump-guest-memory) while the machine ran.\n"
     "  Nobody logged in to the machine for it."),
    ("TW-02", "tw-ws07-disk.raw", t_disk,
     "Disk of tw-ws07, 3 GB. The machine was paused first; the copy\n"
     "  was made by the hypervisor (qemu-img convert) from outside."),
    ("TW-03", "fw-tw-ws07.pcap", "2027-06-04 12:20 UTC",
     "Packets of 10.38.7.57 (tw-ws07) at Tidewell's firewall, 2 to 4\n"
     "  June, exported from the firewall's packet store. Logins from\n"
     "  the remote access to the workstation don't pass the firewall\n"
     "  and aren't in it."),
]
print("""CUSTODY RECORD                                case TW-2027-01
Tidewell Systems, server room. All times UTC.

Taken by:   Emil Sandvik (Tidewell Systems)
Reason:     Corvane Logistics reported a login with a Tidewell
            account from Tidewell's remote access, 4 June 00:40.
Machine:    tw-ws07, virtual workstation of I. Kos (ikos),
            10.38.7.57, on host vh2.
""")
for tag, name, when, how in items:
    size = os.path.getsize(os.path.join(E, name))
    print(f"{tag}  {name}\n  taken {when}, {size} bytes\n  {how}\n"
          f"  SHA-256:\n  {sha(name)}\n")
print("""Kept:       originals on vh2, folder /srv/cases/TW-2027-01,
            readable by E. Sandvik only.
Copies:     one, for the examination agreed on 7 June 2027.

Hand-over
  2027-06-07 15:40  E. Sandvik -> analysis machine kali-dfir, by
                    encrypted transfer. Hashes checked on arrival
                    by: ______________________""")
